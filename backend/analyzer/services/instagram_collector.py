import json
import os
import re
from pathlib import Path
from datetime import datetime, timedelta
from datetime import timezone as dt_timezone
from urllib.parse import urlparse

import httpx2
import requests
import instaloader
from django.conf import settings
from django.utils import timezone

from analyzer.models import InstagramPage
from .sample_snapshots import SAMPLE_SNAPSHOTS


class CollectorError(Exception):
    """خطای اختصاصی هنگام ناتوانی در دریافت اطلاعات پیج"""
    pass


class ProfileIdentityError(CollectorError):
    pass


class InstagramRateLimitError(CollectorError):
    pass


def _env_value(name: str, default: str = "") -> str:
    """Read process environment first, then Django's loaded project settings."""
    return os.environ.get(name, getattr(settings, name, default)).strip()


def _safe_collector_failure(exc: Exception) -> str:
    """Return a useful diagnostic without exposing request headers or cookies."""
    status_code = getattr(exc, "status_code", None)
    response = getattr(exc, "response", None)
    if status_code is None and response is not None:
        status_code = getattr(response, "status_code", None)
    if status_code is None:
        match = re.search(r"\b(401|403|404|429)\b", str(exc))
        status_code = int(match.group(1)) if match else None

    if status_code == 401:
        return "اینستاگرام نشست ورود را نپذیرفت (401)"
    if status_code == 403:
        return "اینستاگرام دسترسی این درخواست را رد کرد (403)"
    if status_code == 404:
        return "پیج پیدا نشد (404)"
    if status_code == 429:
        return "اینستاگرام موقتاً درخواست‌ها را محدود کرده (429)"

    message = str(exc) if isinstance(exc, CollectorError) else ""
    if "کد 403" in message or "پاسخ 403" in message:
        return "اینستاگرام دسترسی این درخواست را رد کرد (403)"
    if "کد 401" in message or "پاسخ 401" in message:
        return "اینستاگرام نشست ورود را نپذیرفت (401)"
    if "کد 429" in message or "Rate Limit" in message or "محدود" in message:
        return "اینستاگرام موقتاً درخواست‌ها را محدود کرده (429)"
    if "LoginRequiredException" in type(exc).__name__ or "ورود (Login)" in message:
        return "اینستاگرام برای این درخواست ورود معتبر می‌خواهد"
    if isinstance(exc, requests.RequestException) or "Connection" in type(exc).__name__:
        return "اتصال به اینستاگرام برقرار نشد"
    return "پاسخ قابل استفاده دریافت نشد"


def extract_username(raw_input: str) -> str:
    """استخراج یوزرنیم تمیز از لینک اینستاگرام یا @username"""
    text = (raw_input or "").strip()
    if not text:
        raise CollectorError("لطفاً آدرس پیج یا یوزرنیم را وارد کنید.")

    if "instagram.com" in text.lower():
        if not text.startswith(("http://", "https://")):
            text = "https://" + text
        parsed = urlparse(text)
        path_parts = [p for p in parsed.path.split("/") if p]
        if not path_parts:
            raise CollectorError("لینک اینستاگرام معتبر نیست.")
        username = path_parts[0]
    else:
        username = text.lstrip("@").split("/")[0].split("?")[0]

    username = username.strip().lower()
    if not re.match(r"^[a-z0-9._]{1,30}$", username):
        raise CollectorError("فرمت یوزرنیم اینستاگرام معتبر نیست.")

    return username


def _extract_hashtags(caption: str) -> list:
    if not caption:
        return []
    return re.findall(r"#([\w\u0600-\u06FF]+)", caption)


def _normalize_utf8_text(value: str) -> str:
    """Repair text whose UTF-8 bytes were previously interpreted as Latin-1."""
    text = value or ""
    if not text:
        return ""
    if "Ù" in text or "Ã" in text or "â" in text:
        for first_encoding in ("latin-1", "cp1252"):
            try:
                repaired = text.encode(first_encoding).decode("utf-8")
                if repaired and repaired != text:
                    return repaired
            except (UnicodeEncodeError, UnicodeDecodeError):
                continue
    return text


def _validate_profile_username(requested_username: str, fetched_data: dict) -> dict:
    actual_username = (fetched_data.get("username") or "").strip().lower()
    if actual_username != requested_username:
        actual_label = f"@{actual_username}" if actual_username else "نامشخص"
        raise ProfileIdentityError(
            f"هویت پیج تأیید نشد: برای @{requested_username} اطلاعات {actual_label} دریافت شد. "
            "برای جلوگیری از تحلیل حساب اشتباه، داده‌ها ذخیره نشدند."
        )
    return fetched_data


def _session_cookies() -> dict:
    """کوکی‌های لازم برای API وب اینستاگرام از روی env"""
    sessionid = _env_value("INSTAGRAM_SESSIONID")
    if not sessionid:
        return {}
    ds_user_id = _env_value("INSTAGRAM_DS_USER_ID")
    if not ds_user_id and "%3A" in sessionid:
        ds_user_id = sessionid.split("%3A", 1)[0]
    cookies = {"sessionid": sessionid}
    if ds_user_id:
        cookies["ds_user_id"] = ds_user_id
    csrftoken = _env_value("INSTAGRAM_CSRFTOKEN")
    if csrftoken:
        cookies["csrftoken"] = csrftoken
    return cookies


def _post_from_node(node: dict) -> dict:
    """تبدیل گرهٔ پست اینستاگرام به ساختار یکسان پست‌های پروژه"""
    typename = node.get("__typename", "")
    if typename == "GraphSidecar":
        post_type = "carousel"
    elif typename in ("GraphVideo", "GraphReel") or node.get("is_video"):
        post_type = "reel"
    else:
        post_type = "image"

    caption_text = ""
    caption_edges = (node.get("edge_media_to_caption") or {}).get("edges") or []
    if caption_edges:
        caption_text = caption_edges[0].get("node", {}).get("text", "") or ""
    caption_text = _normalize_utf8_text(caption_text)

    taken_at = node.get("taken_at_timestamp")
    timestamp = (
        datetime.fromtimestamp(int(taken_at), tz=dt_timezone.utc).isoformat()
        if taken_at
        else ""
    )

    return {
        "shortcode": node.get("shortcode", ""),
        "type": post_type,
        "likes": max(0, int((node.get("edge_liked_by") or {}).get("count") or node.get("edge_media_preview_like", {}).get("count") or 0)),
        "comments": max(0, int((node.get("edge_media_to_comment") or {}).get("count") or 0)),
        "caption": caption_text,
        "hashtags": _extract_hashtags(caption_text),
        "timestamp": timestamp,
    }


def _fetch_via_web_api(username: str, max_posts: int = 12) -> dict:
    """
    دریافت پروفایل + پست‌های اخیر از endpoint داخلی وب اینستاگرام.
    یک request واحد، سریع‌تر و پایدارتر از Instaloader است.
    """
    cookies = _session_cookies()
    headers = {
        "X-IG-App-ID": "936619743392459",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": f"https://www.instagram.com/{username}/",
        "X-Requested-With": "XMLHttpRequest",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
    }
    if cookies.get("csrftoken"):
        headers["X-CSRFToken"] = cookies["csrftoken"]

    proxy = _env_value("INSTAGRAM_PROXY")
    client_kwargs = {"http2": True, "timeout": 15, "follow_redirects": False}
    if proxy:
        client_kwargs["proxy"] = proxy

    try:
        with httpx2.Client(**client_kwargs) as client:
            resp = client.get(
                "https://www.instagram.com/api/v1/users/web_profile_info/",
                params={"username": username},
                headers=headers,
                cookies=cookies,
            )
    except httpx2.HTTPError as exc:
        raise CollectorError(f"خطا در اتصال به اینستاگرام: {exc}") from exc

    if resp.status_code == 429:
        raise InstagramRateLimitError(
            "اینستاگرام درخواست را محدود کرده است (429). برای جلوگیری از تشدید محدودیت، "
            "درخواست دیگری ارسال نشد؛ کمی صبر کنید و بعد با نشست ورود معتبر دوباره تلاش کنید."
        )
    if resp.status_code == 404:
        if "not-logged-in" in resp.text:
            raise InstagramRateLimitError(
                "اینستاگرام دسترسی به API وب را برای این نشست یا IP موقتاً محدود کرده است. "
                "کمی صبر کنید، نشست ورود معتبر بگذارید یا از یک IP/پروکسی دیگر استفاده کنید."
            )
        raise CollectorError(f"پیج @{username} پیدا نشد.")
    if resp.status_code != 200:
        raise CollectorError(
            f"اینستاگرام به درخواست ما پاسخ نداد (کد {resp.status_code}). "
            "نشست ورود و دسترسی شبکه را بررسی کنید."
        )

    try:
        user = resp.json()["data"]["user"]
    except (ValueError, KeyError, TypeError) as exc:
        raise CollectorError("پاسخ اینستاگرام نامعتبر بود؛ دوباره تلاش کنید.") from exc

    if not user:
        raise CollectorError(f"پیج @{username} پیدا نشد.")
    if user.get("is_private"):
        raise CollectorError(f"پیج @{username} خصوصی (Private) است و امکان تحلیل آن وجود ندارد.")

    media_edge = user.get("edge_owner_to_timeline_media") or {}
    edges = (media_edge.get("edges") or [])[:max_posts]

    posts_data = [_post_from_node(edge.get("node") or {}) for edge in edges]

    return {
        "username": (user.get("username") or username).lower(),
        "full_name": _normalize_utf8_text(user.get("full_name") or user.get("username") or username),
        "bio": _normalize_utf8_text(user.get("biography") or ""),
        "profile_pic_url": user.get("profile_pic_url_hd") or user.get("profile_pic_url") or "",
        "followers_count": int((user.get("edge_followed_by") or {}).get("count") or 0),
        "following_count": int((user.get("edge_follow") or {}).get("count") or 0),
        "posts_count": int((user.get("edge_owner_to_timeline_media") or {}).get("count") or 0),
        "is_verified": bool(user.get("is_verified")),
        "posts": posts_data,
        "data_source": "live",
    }


def _fetch_via_embed(username: str, max_posts: int = 12) -> dict:
    """
    دریافت اطلاعات پیج از صفحهٔ embed اینستاگرام.
    این مسیر به‌جای API وب (که معمولاً محدود می‌شود) از HTML صفحهٔ امبد استفاده می‌کند
    و با نشست ورود معتبر همین داده‌های پروفایل و پست‌های اخیر را برمی‌گرداند.
    """
    cookies = _session_cookies()
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": f"https://www.instagram.com/{username}/",
        "sec-fetch-dest": "iframe",
        "sec-fetch-mode": "navigate",
        "sec-fetch-site": "same-origin",
    }
    proxy = _env_value("INSTAGRAM_PROXY")
    client_kwargs = {"http2": True, "timeout": 20, "follow_redirects": False}
    if proxy:
        client_kwargs["proxy"] = proxy

    try:
        with httpx2.Client(**client_kwargs) as client:
            resp = client.get(
                f"https://www.instagram.com/{username}/embed/",
                headers=headers,
                cookies=cookies,
            )
    except httpx2.HTTPError as exc:
        raise CollectorError(f"خطا در اتصال به اینستاگرام: {exc}") from exc

    if resp.status_code == 429:
        raise InstagramRateLimitError(
            "اینستاگرام درخواست را محدود کرده است (429). کمی صبر کنید و دوباره تلاش کنید."
        )
    if resp.status_code in (301, 302, 303, 307, 308):
        raise CollectorError(
            "صفحهٔ embed اینستاگرام بدون نشست ورود معتبر در دسترس نیست."
        )
    if resp.status_code == 404:
        raise CollectorError(f"پیج @{username} پیدا نشد.")
    if resp.status_code != 200:
        raise CollectorError(
            f"اینستاگرام به درخواست embed پاسخ نداد (کد {resp.status_code})."
        )

    match = re.search(r'"contextJSON":"((?:\\.|[^"\\])*)"', resp.text)
    if not match:
        raise CollectorError("دادهٔ صفحهٔ embed اینستاگرام قابل خواندن نبود.")
    try:
        payload = json.loads(json.loads('"' + match.group(1) + '"'))
        context = payload.get("context") or {}
    except ValueError as exc:
        raise CollectorError("دادهٔ صفحهٔ embed اینستاگرام قابل خواندن نبود.") from exc

    if not context.get("username"):
        raise CollectorError(f"پیج @{username} پیدا نشد.")

    posts_data = [
        _post_from_node(item.get("shortcode_media") or {})
        for item in (context.get("graphql_media") or [])[:max_posts]
        if item.get("shortcode_media")
    ]

    return {
        "username": (context.get("username") or username).lower(),
        "full_name": _normalize_utf8_text(context.get("full_name") or context.get("username") or username),
        "bio": "",
        "profile_pic_url": context.get("profile_pic_url") or "",
        "followers_count": int(context.get("followers_count") or 0),
        "following_count": 0,
        "posts_count": int(context.get("posts_count") or 0),
        "is_verified": bool(context.get("is_verified") or context.get("verified")),
        "posts": posts_data,
        "data_source": "live",
    }


def _fetch_live_with_instaloader(username: str, max_posts: int = 12) -> dict:
    """تلاش برای دریافت دیتای واقعی پیج عمومی با کتابخانه Instaloader"""
    loader = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        quiet=True,
        request_timeout=15,
    )

    session_username = getattr(settings, "INSTAGRAM_USERNAME", "")
    session_path = getattr(settings, "INSTAGRAM_SESSION_FILE", "")
    candidates = []
    if session_path:
        candidates.append(session_path)
    candidates.extend([
        os.path.join(settings.BASE_DIR, "insta_session"),
        os.path.join(os.getcwd(), "insta_session"),
    ])
    if session_username:
        candidates.extend([
            os.path.join(settings.BASE_DIR, f"insta_session-{session_username}"),
            os.path.join(os.getcwd(), f"insta_session-{session_username}"),
        ])
    for directory in dict.fromkeys([str(settings.BASE_DIR), os.getcwd()]):
        candidates.extend(str(path) for path in Path(directory).glob("insta_session*"))

    session_loaded = False
    for candidate in dict.fromkeys(candidates):
        if candidate and os.path.exists(candidate):
            try:
                loader.load_session_from_file(session_username or os.path.basename(candidate).replace("insta_session-", ""), filename=candidate)
                session_loaded = True
                break
            except Exception:
                continue

    # روش ۱: احراز هویت با کوکی sessionid مرورگر (پایدارترین روش، بدون checkpoint)
    sessionid = _env_value("INSTAGRAM_SESSIONID")
    if not session_loaded and sessionid:
        try:
            cookie_jar = loader.context._session.cookies
            cookie_jar.set("sessionid", sessionid, domain=".instagram.com")
            # در فرمت sessionid اینستاگرام، بخش قبل از %3A همان ds_user_id است
            ds_user_id = _env_value("INSTAGRAM_DS_USER_ID")
            if not ds_user_id and "%3A" in sessionid:
                ds_user_id = sessionid.split("%3A", 1)[0]
            if ds_user_id:
                cookie_jar.set("ds_user_id", ds_user_id, domain=".instagram.com")
            csrftoken = _env_value("INSTAGRAM_CSRFTOKEN")
            if csrftoken:
                cookie_jar.set("csrftoken", csrftoken, domain=".instagram.com")
            session_loaded = True
        except Exception:
            session_loaded = False

    # روش ۲: لاگین با یوزرنیم/پسورد محیطی
    instagram_password = _env_value("INSTAGRAM_PASSWORD")
    if not session_loaded and session_username and instagram_password:
        try:
            loader.login(session_username, instagram_password)
            session_file = session_path or os.path.join(settings.BASE_DIR, "insta_session")
            loader.save_session_to_file(session_username, filename=session_file)
            session_loaded = True
        except Exception as exc:
            raise CollectorError(
                f"ورود به اینستاگرام با یوزرنیم «{session_username}» ناموفق بود "
                f"({type(exc).__name__}). نشست ورود یا تأیید دو مرحله‌ای را بررسی کنید."
            ) from exc

    try:
        profile = instaloader.Profile.from_username(loader.context, username)
    except instaloader.exceptions.LoginRequiredException as exc:
        raise CollectorError(
            "اینستاگرام بدون ورود (Login) اجازه دریافت اطلاعات پیج را نمی‌دهد. "
            "لطفاً INSTAGRAM_USERNAME و INSTAGRAM_PASSWORD را در متغیرهای محیطی تنظیم کنید "
            "یا فایل سشن instaloader بسازید."
        ) from exc

    if profile.is_private:
        raise CollectorError(f"پیج @{username} خصوصی (Private) است و امکان تحلیل آن وجود ندارد.")

    posts_data = []
    try:
        for idx, post in enumerate(profile.get_posts()):
            if idx >= max_posts:
                break
            if post.typename == "GraphSidecar":
                post_type = "carousel"
            elif post.is_video or post.typename == "GraphVideo":
                post_type = "reel"
            else:
                post_type = "image"

            caption = _normalize_utf8_text(post.caption or "")
            posts_data.append({
                "shortcode": post.shortcode,
                "type": post_type,
                "likes": max(0, int(post.likes or 0)),
                "comments": max(0, int(post.comments or 0)),
                "caption": caption,
                "hashtags": _extract_hashtags(caption),
                "timestamp": post.date_utc.isoformat(),
            })
    except Exception as exc:
        if int(profile.mediacount or 0) > 0:
            raise CollectorError(
                f"اطلاعات پروفایل @{username} دریافت شد، اما اطلاعات پست‌ها به دلیل محدودیت اینستاگرام کامل نیست؛ "
                "برای جلوگیری از گزارش نادرست، تحلیل انجام نشد. کمی بعد دوباره تلاش کنید."
            ) from exc

    return {
        "username": profile.username.lower(),
        "full_name": _normalize_utf8_text(profile.full_name or profile.username),
        "bio": _normalize_utf8_text(profile.biography or ""),
        "profile_pic_url": profile.profile_pic_url or "",
        "followers_count": int(profile.followers or 0),
        "following_count": int(profile.followees or 0),
        "posts_count": int(profile.mediacount or 0),
        "is_verified": bool(profile.is_verified),
        "posts": posts_data,
        "data_source": "live",
    }


def get_instagram_page_data(raw_target: str, force_refresh: bool = False) -> InstagramPage:
    """
    دریافت اطلاعات پیج؛ در صورت وجود کش معتبر و force_refresh=False از همان استفاده می‌شود.
    """
    username = extract_username(raw_target)

    if not force_refresh:
        cached = InstagramPage.objects.filter(username=username).first()
        if (
            cached is not None
            and cached.identity_verified
            and cached.data_source == "live"
            and cached.posts_snapshot
            and cached.last_fetched_at is not None
            and timezone.now() - cached.last_fetched_at < timedelta(hours=6)
        ):
            return cached

    # لایه ۲: دریافت زنده از اینستاگرام (API وب، سپس صفحهٔ embed و در نهایت Instaloader)
    fetched_data = None
    live_errors = []

    def _sample_snapshot_fallback():
        if username in SAMPLE_SNAPSHOTS:
            return {**SAMPLE_SNAPSHOTS[username], "data_source": "demo_snapshot"}
        return None

    sources = (
        ("API وب", lambda: _fetch_via_web_api(username, max_posts=12)),
        ("صفحهٔ امبد", lambda: _fetch_via_embed(username, max_posts=12)),
        ("Instaloader", lambda: _fetch_live_with_instaloader(username, max_posts=12)),
    )
    for source_label, fetch in sources:
        try:
            fetched_data = _validate_profile_username(username, fetch())
            break
        except ProfileIdentityError:
            fetched_data = _sample_snapshot_fallback()
            if fetched_data is None:
                raise
            break
        except Exception as exc:
            live_errors.append((source_label, _safe_collector_failure(exc)))
            fetched_data = _sample_snapshot_fallback()
            if fetched_data is not None:
                break

    # Never attach another account's sample data to an arbitrary username.
    if fetched_data is None:
        if username in SAMPLE_SNAPSHOTS:
            snap = SAMPLE_SNAPSHOTS[username]
            fetched_data = {**snap, "data_source": "demo_snapshot"}
        else:
            detail = "؛ ".join(f"{source}: {reason}" for source, reason in live_errors)
            if any("429" in reason for _, reason in live_errors):
                next_step = (
                    "برای اینکه محدودیت شدیدتر نشود، فعلاً دوباره درخواست نزنید. پس از رفع محدودیت، "
                    "نشست ورود معتبر را در تنظیمات محیطی بک‌اند قرار دهید و بک‌اند را دوباره اجرا کنید."
                )
            else:
                next_step = (
                    "اگر پیج خصوصی است، عمومی بودن آن را بررسی کنید؛ در غیر این صورت "
                    "محدودیت موقت اینستاگرام یا تنظیم نشست ورود را بررسی کنید."
                )
            raise CollectorError(
                f"دریافت اطلاعات واقعی @{username} انجام نشد ({detail}). "
                f"دادهٔ نمونه جایگزین نشده است. {next_step}"
            )

    fetched_data = _validate_profile_username(username, fetched_data)

    # ذخیره یا بروزرسانی در دیتابیس
    page, _ = InstagramPage.objects.update_or_create(
        username=username,
        defaults={
            "full_name": fetched_data["full_name"],
            "bio": fetched_data["bio"],
            "profile_pic_url": fetched_data["profile_pic_url"],
            "followers_count": fetched_data["followers_count"],
            "following_count": fetched_data["following_count"],
            "posts_count": fetched_data["posts_count"],
            "is_verified": fetched_data["is_verified"],
            "posts_snapshot": fetched_data["posts"],
            "data_source": fetched_data["data_source"],
            "identity_verified": True,
        },
    )
    return page
