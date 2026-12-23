from collections import Counter
from datetime import datetime
from analyzer.models import InstagramPage

PERSIAN_WEEKDAYS = {
    0: "دوشنبه",
    1: "سه‌شنبه",
    2: "چهارشنبه",
    3: "پنج‌شنبه",
    4: "جمعه",
    5: "شنبه",
    6: "یکشنبه",
}

FORMAT_LABELS = {
    "reel": "ریلز",
    "carousel": "اسلایدی",
    "image": "تک‌عکس",
}

CTA_KEYWORDS = ["نظرت", "کامنت", "بنویس", "ذخیره", "بفرست", "کدوم", "لینک", "دایرکت", "؟", "?"]


def _detect_niche(bio: str, captions: list) -> str:
    def normalize(text: str) -> str:
        return text.lower().replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")

    bio_text = normalize(bio or "")
    caption_text = normalize(" ".join(captions or []))
    niche_keywords = {
        "فروشگاهی و معرفی محصول": ["فروشگاه", "خرید", "تخفیف", "قیمت", "سفارش", "گجت", "محصول", "فروش آنلاین", "shop", "store"],
        "تکنولوژی و آموزش": ["برنامه نویسی", "کدنویسی", "هوش مصنوعی", "پایتون", "جنگو", "تکنولوژی", "نرم افزار", "technology", "software", "ai"],
        "کافه، رستوران و خوراکی": ["کافه", "قهوه", "رستوران", "غذا", "باریستا", "منو", "آشپزی", "دستور پخت", "recipe", "restaurant"],
        "زیبایی و مراقبت شخصی": ["زیبایی", "آرایش", "میکاپ", "مراقبت پوست", "مراقبت مو", "پوست", "مو", "skincare", "makeup"],
        "ورزش و تناسب اندام": ["ورزش", "بدنسازی", "تناسب اندام", "فیتنس", "تمرین", "مربی", "fitness", "workout"],
        "مد و پوشاک": ["پوشاک", "لباس", "استایل", "مد", "مزون", "fashion", "style", "clothing"],
        "سفر و گردشگری": ["سفر", "گردشگری", "تور", "اقامتگاه", "هتل", "طبیعت گردی", "travel", "tourism"],
        "آموزش و یادگیری": ["آموزش", "مدرس", "دوره آموزشی", "کلاس", "یادگیری", "تدریس", "tutorial", "course"],
    }

    scores = {
        niche: sum(2 for keyword in keywords if keyword in bio_text)
        + sum(1 for keyword in keywords if keyword in caption_text)
        for niche, keywords in niche_keywords.items()
    }
    best_niche = max(scores, key=scores.get)
    return best_niche if scores[best_niche] else "عمومی و تولید محتوا"


def calculate_page_metrics(page: InstagramPage) -> dict:
    """محاسبه دقیق تمام شاخص‌های آماری و داده‌های نمودارها"""
    posts = page.posts_snapshot or []
    followers = max(page.followers_count, 1)

    if not posts:
        return {
            "health_score": 30 if page.data_source != "unavailable" else 0,
            "data_available": page.data_source != "unavailable",
            "engagement_rate": 0.0,
            "avg_likes": 0.0,
            "avg_comments": 0.0,
            "posts_per_week": 0.0,
            "posting_frequency_text": "نامشخص",
            "detected_niche": _detect_niche(page.bio, []),
            "best_posting_time": "پیشنهاد پیش‌فرض: ۱۸ تا ۲۱",
            "content_stats": {
                "avg_caption_length": 0,
                "cta_ratio": 0.0,
                "avg_hashtags": 0.0,
                "top_hashtags": [],
            },
            "charts": {
                "recent_posts": [],
                "format_distribution": [],
            },
        }

    total_likes = sum(p.get("likes", 0) for p in posts)
    total_comments = sum(p.get("comments", 0) for p in posts)
    count = len(posts)

    avg_likes = round(total_likes / count, 1)
    avg_comments = round(total_comments / count, 1)
    engagement_rate = round(((avg_likes + avg_comments) / followers) * 100, 2)

    # تحلیل تاریخ‌ها و نظم انتشار + ساعت طلایی
    timestamps = []
    weekday_scores = Counter()
    hour_scores = Counter()

    for p in posts:
        eng = p.get("likes", 0) + p.get("comments", 0) * 2
        ts_str = p.get("timestamp")
        if ts_str:
            try:
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                timestamps.append(dt)
                weekday_scores[PERSIAN_WEEKDAYS[dt.weekday()]] += eng
                hour_scores[dt.hour] += eng
            except ValueError:
                pass

    if len(timestamps) >= 2:
        span_days = max((max(timestamps) - min(timestamps)).days, 1)
        posts_per_week = round((len(timestamps) / span_days) * 7, 1)
    else:
        posts_per_week = 1.0

    posting_frequency_text = f"{posts_per_week} پست در هفته"

    top_days = [day for day, _ in weekday_scores.most_common(2)]
    best_hour = hour_scores.most_common(1)[0][0] if hour_scores else 19
    best_days_text = " و ".join(top_days) if top_days else "شنبه و سه‌شنبه"
    best_posting_time = f"{best_days_text}، حدود ساعت {best_hour} تا {min(best_hour + 2, 23)}"

    # تحلیل فرمت‌ها (Reels vs Carousel vs Image)
    format_counts = Counter()
    format_eng_sums = Counter()
    for p in posts:
        ptype = p.get("type", "image")
        format_counts[ptype] += 1
        format_eng_sums[ptype] += p.get("likes", 0) + p.get("comments", 0)

    format_distribution = []
    for key in ["reel", "carousel", "image"]:
        cnt = format_counts.get(key, 0)
        pct = round((cnt / count) * 100, 1)
        avg_fmt_eng = round(format_eng_sums[key] / cnt, 1) if cnt else 0
        format_distribution.append({
            "key": key,
            "name": FORMAT_LABELS[key],
            "count": cnt,
            "percentage": pct,
            "avg_engagement": avg_fmt_eng,
        })

    # دیتای نمودار ۱۰-۱۲ پست اخیر (از قدیمی به جدید برای نمایش مرتب روی نمودار)
    ordered_posts = list(reversed(posts))
    recent_posts_chart = []
    for idx, p in enumerate(ordered_posts, start=1):
        dt_str = (p.get("timestamp") or "")[:10]
        recent_posts_chart.append({
            "label": f"پست {idx}",
            "shortcode": p.get("shortcode", ""),
            "type": FORMAT_LABELS.get(p.get("type", "image"), "پست"),
            "likes": p.get("likes", 0),
            "comments": p.get("comments", 0),
            "date": dt_str,
        })

    # تحلیل کیفیت کپشن و هشتگ
    captions = [p.get("caption", "") for p in posts]
    avg_caption_length = round(sum(len(c) for c in captions) / count, 1)
    cta_count = sum(1 for c in captions if any(kw in c for kw in CTA_KEYWORDS))
    cta_ratio = round((cta_count / count) * 100, 1)

    all_hashtags = []
    for p in posts:
        all_hashtags.extend(p.get("hashtags", []))
    avg_hashtags = round(len(all_hashtags) / count, 1)
    top_hashtags = [f"#{tag}" for tag, _ in Counter(all_hashtags).most_common(6)]

    # محاسبه امتیاز سلامت پیج (۰ تا ۱۰۰) با فرمول وزن‌دار
    # 1. نرخ تعامل (حداکثر 40 امتیاز)
    er_score = min(40, (engagement_rate / 4.0) * 40)
    # 2. نظم انتشار (حداکثر 20 امتیاز)
    freq_score = min(20, (posts_per_week / 3.5) * 20)
    # 3. استفاده از ریلز و تنوع فرمت (حداکثر 20 امتیاز)
    reels_pct = next((f["percentage"] for f in format_distribution if f["key"] == "reel"), 0)
    used_formats = sum(1 for f in format_distribution if f["count"] > 0)
    format_score = min(20, (reels_pct / 50.0) * 12 + (used_formats / 3.0) * 8)
    # 4. کیفیت کپشن، CTA و هشتگ (حداکثر 20 امتیاز)
    caption_score = min(10, (cta_ratio / 70.0) * 10) + min(10, (avg_hashtags / 4.0) * 10)

    health_score = int(round(min(100, max(15, er_score + freq_score + format_score + caption_score))))

    return {
        "health_score": health_score,
        "data_available": page.data_source != "unavailable",
        "engagement_rate": engagement_rate,
        "avg_likes": avg_likes,
        "avg_comments": avg_comments,
        "posts_per_week": posts_per_week,
        "posting_frequency_text": posting_frequency_text,
        "detected_niche": _detect_niche(page.bio, captions),
        "best_posting_time": best_posting_time,
        "content_stats": {
            "avg_caption_length": avg_caption_length,
            "cta_ratio": cta_ratio,
            "avg_hashtags": avg_hashtags,
            "top_hashtags": top_hashtags,
        },
        "charts": {
            "recent_posts": recent_posts_chart,
            "format_distribution": format_distribution,
        },
    }
