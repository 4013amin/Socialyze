import os
import re
from pathlib import Path
from datetime import timedelta
from urllib.parse import urlparse
from django.utils import timezone
import instaloader
from django.conf import settings

from analyzer.models import InstagramPage
from .sample_snapshots import SAMPLE_SNAPSHOTS


class CollectorError(Exception):
    """خطای اختصاصی هنگام ناتوانی در دریافت اطلاعات پیج"""
    pass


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
    )
    # جلوگیری از معطلی زیاد اگر اینستاگرام بلاک کند
    loader.context.request_timeout = 10

    session_path = getattr(settings, "INSTAGRAM_SESSION_FILE", "")
    instagram_username = getattr(settings, "INSTAGRAM_USERNAME", "")
    candidates = []
    if session_path:
        candidates.append(session_path)
    candidates.extend([
        os.path.join(settings.BASE_DIR, "insta_session"),
        os.path.join(os.getcwd(), "insta_session"),
    ])
    if instagram_username:
        candidates.extend([
            os.path.join(settings.BASE_DIR, f"insta_session-{instagram_username}"),
            os.path.join(os.getcwd(), f"insta_session-{instagram_username}"),
        ])
    for directory in dict.fromkeys([str(settings.BASE_DIR), os.getcwd()]):
        candidates.extend(str(path) for path in Path(directory).glob("insta_session*"))

    for candidate in dict.fromkeys(candidates):
        if candidate and os.path.exists(candidate):
            session_username = instagram_username or os.path.basename(candidate).replace("insta_session-", "")
            try:
                loader.load_session_from_file(session_username, filename=candidate)
                break
            except Exception:
                continue

    profile = instaloader.Profile.from_username(loader.context, username)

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
    معماری ۳ لایه برای جمع‌آوری دیتای پیج:
    1) بررسی کش دیتابیس (کمتر از ۲۴ ساعت)
    2) دریافت زنده با Instaloader
    3) استفاده از دیتای نمایشی فقط برای نام‌های نمونهٔ مشخص
    """
    username = extract_username(raw_target)

    # لایه ۱: کش دیتابیس
    existing_page = InstagramPage.objects.filter(username=username).first()
    if (
        existing_page
        and not force_refresh
        and existing_page.posts_snapshot
        and existing_page.last_fetched_at >= timezone.now() - timedelta(hours=24)
        and (
            existing_page.data_source == "live"
            or (
                existing_page.data_source == "demo_snapshot"
                and username in SAMPLE_SNAPSHOTS
            )
        )
    ):
        return existing_page

    # لایه ۲: دریافت زنده از اینستاگرام
    fetched_data = None
    try:
        fetched_data = _fetch_live_with_instaloader(username, max_posts=12)
    except CollectorError:
        raise
    except Exception as exc:
        live_error = exc
    else:
        live_error = None

    # Never attach another account's sample data to an arbitrary username.
    if fetched_data is None:
        if username in SAMPLE_SNAPSHOTS:
            snap = SAMPLE_SNAPSHOTS[username]
            fetched_data = {**snap, "data_source": "demo_snapshot"}
        else:
            raise CollectorError(
                f"دریافت اطلاعات واقعی @{username} از اینستاگرام ممکن نشد؛ "
                "برای جلوگیری از نمایش آمار پیج دیگر، دادهٔ نمونه جایگزین نشد. "
                "دسترسی یا سشن ورود Instaloader را بررسی کنید و کمی بعد دوباره تلاش کنید."
            ) from live_error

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
        },
    )
    return page