from analyzer.models import InstagramPage

# نام نمایشی فرمت‌های محتوا (فهرست معادل metrics_engine.FORMAT_LABELS برای استفاده مستقل این موتور)
FORMAT_LABELS = {
    "reel": "ریلز",
    "carousel": "اسلایدی",
    "image": "تک‌عکس",
}

NICHE_CONTENT_IDEAS = {
    "فروشگاهی و معرفی محصول": [
        {
            "format": "ریلز",
            "title": "مقایسه قبل و بعد یا تست واقعی محصول پرفروش",
            "hook": "فکر می‌کنی این محصول واقعاً ارزشش رو داره؟ این تست رو ببین!",
            "description": "در ۳۰ ثانیه کاربرد واقعی محصول را در زندگی روزمره نشان دهید و در پایان قیمت یا شرایط ارسال را بپرسید.",
        },
        {
            "format": "اسلایدی",
            "title": "۵ اشتباه رایج هنگام خرید محصولات این حوزه",
            "hook": "قبل از خرید، اسلاید سوم رو حتماً بخون تا پولت رو هدر ندی!",
            "description": "در هر اسلاید یک نکته آموزشی برای انتخاب بهتر بدهید و اسلاید آخر را به معرفی محصول خودتان اختصاص دهید.",
        },
        {
            "format": "ریلز",
            "title": "پشت صحنه بسته‌بندی و ارسال سفارش‌های مشتریان",
            "hook": "یه روز شلوغ توی بخش ارسال سفارش‌های امروز شما 📦",
            "description": "نمایش فرآیند آماده‌سازی سفارش‌ها باعث افزایش شدید اعتماد مخاطبان جدید برای خرید می‌شود.",
        },
    ],
    "تکنولوژی و آموزش": [
        {
            "format": "ریلز",
            "title": "معرفی ۳ ابزار یا ترفند کاربردی زیر ۶۰ ثانیه",
            "hook": "این ۳ تا ابزار رایگان کار یک روزت رو توی ۱۰ دقیقه انجام می‌دن!",
            "description": "خیلی سریع روی اسکرین‌رکورد ابزارها را نشان دهید و از مخاطب بخواهید پست را ذخیره کند.",
        },
        {
            "format": "اسلایدی",
            "title": "نقشه راه گام‌به‌گام یادگیری یک مهارت جدید",
            "hook": "اگه بخوای از صفر شروع کنی، دقیقاً این مسیر رو برو 👇",
            "description": "محتوای اسلایدی آموزشی بالاترین نرخ ذخیره (Save) را دارد؛ منابع رایگان را در اسلاید آخر معرفی کنید.",
        },
        {
            "format": "تک‌عکس",
            "title": "نظرسنجی و مقایسه دو فناوری محبوب",
            "hook": "تیم A یا تیم B؟ توی کامنت‌ها دلیلش رو بنویس!",
            "description": "طراحی یک مقایسه ساده و چالشی برای افزایش کامنت و بحث تخصصی زیر پست.",
        },
    ],
    "کافه، رستوران و خوراکی": [
        {
            "format": "ریلز",
            "title": "ویدیوی ASMR از آماده‌سازی آیتم محبوب منو",
            "hook": "فقط به صدای آماده شدن این سفارش گوش بده... ☕✨",
            "description": "با کات‌های سریع و صدای واقعی آماده‌سازی، حس تجربه حضوری را به مخاطب منتقل کنید.",
        },
        {
            "format": "اسلایدی",
            "title": "چطور توی خونه کیفیت کافه‌ای داشته باشیم؟",
            "hook": "۴ رازی که باعث می‌شه طعم قهوه‌ات مثل باریستاها بشه!",
            "description": "آموزش نکات ساده خانگی باعث ایجاد تعامل بالا و اشتراک‌گذاری توسط مخاطبان می‌شود.",
        },
        {
            "format": "ریلز",
            "title": "چالش انتخاب آیتم مخفی یا پیشنهاد سرآشپز/باریستا",
            "hook": "امروز یه ترکیب جدید زدیم که توی منو نیست! حدس بزن چیه؟",
            "description": "معرفی آیتم ویژه آخر هفته با دعوت از مخاطبان برای کامنت گذاشتن.",
        },
    ],
    "عمومی و تولید محتوا": [
        {
            "format": "ریلز",
            "title": "پاسخ به پرتکرارترین سوال مخاطبان در ۴۵ ثانیه",
            "hook": "خیلیا توی دایرکت پرسیده بودین چطور این کار رو انجام می‌دم...",
            "description": "یک دغدغه واقعی مخاطبان را مستقیم جلوی دوربین یا با تصویر مرتبط توضیح دهید.",
        },
        {
            "format": "اسلایدی",
            "title": "چک‌لیست کاربردی و قابل ذخیره برای مخاطبان پیج",
            "hook": "این پست رو ذخیره کن که هر وقت خواستی سریع پیداش کنی 🔖",
            "description": "جمع‌بندی نکات مهم حوزه کاری پیج در ۵ تا ۷ اسلاید کوتاه و خوانا.",
        },
        {
            "format": "ریلز",
            "title": "روایت یک تجربه واقعی یا اشتباه مهم در مسیر کاری",
            "hook": "بزرگ‌ترین اشتباهی که اوایل کار کردم و نمی‌خوام تو تکرارش کنی!",
            "description": "محتوای تجربه‌محور و داستان‌گویی بیشترین نرخ تعامل و کامنت را ایجاد می‌کند.",
        },
    ],
}


def run_fallback_analysis(page: InstagramPage, metrics: dict, reason: str = "") -> dict:
    """
    موتور تحلیلگر داخلی بدون نیاز به هوش مصنوعی (Rule-Based + Niche Templates)
    """
    er = metrics.get("engagement_rate", 0.0)
    posts_per_week = metrics.get("posts_per_week", 0.0)
    content_stats = metrics.get("content_stats", {})
    cta_ratio = content_stats.get("cta_ratio", 0.0)
    avg_hashtags = content_stats.get("avg_hashtags", 0.0)
    avg_caption_len = content_stats.get("avg_caption_length", 0.0)
    top_hashtags = content_stats.get("top_hashtags", [])
    niche = metrics.get("detected_niche", "عمومی و تولید محتوا")

    formats = {f["key"]: f for f in metrics.get("charts", {}).get("format_distribution", [])}
    reels_pct = formats.get("reel", {}).get("percentage", 0.0)
    reels_eng = formats.get("reel", {}).get("avg_engagement", 0.0)
    carousel_pct = formats.get("carousel", {}).get("percentage", 0.0)

    strengths = []
    weaknesses = []

    # --- ارزیابی نرخ تعامل ---
    if er >= 3.0:
        strengths.append(f"نرخ تعامل بسیار خوب ({er}%) که نشان‌دهنده ارتباط قوی با مخاطبان است.")
    elif er >= 1.5:
        strengths.append(f"نرخ تعامل در محدوده قابل قبول ({er}%) قرار دارد.")
    else:
        weaknesses.append(f"نرخ تعامل پایین ({er}%) است؛ نیاز به محتوای تعاملی‌تر و قلاب‌های قوی‌تر در شروع پست دارید.")

    # --- ارزیابی فرمت محتوا ---
    if reels_pct >= 35:
        strengths.append(f"استفاده هوشمندانه از ریلز ({reels_pct}% پست‌ها) برای جذب مخاطب جدید و ورود به اکسپلور.")
    else:
        weaknesses.append(f"سهم ریلز کم است ({reels_pct}%)؛ افزایش ریلزهای کوتاه به حداقل ۳۵٪ برای رشد پیج ضروری است.")

    if carousel_pct >= 20:
        strengths.append("تنوع خوب در استفاده از پست‌های اسلایدی که به افزایش نرخ ذخیره (Save) کمک می‌کند.")
    else:
        weaknesses.append("پست‌های اسلایدی (کاروسل) سهم کمی دارند؛ اسلایدهای آموزشی برای بالا بردن زمان ماندگاری کاربر بسیار موثرند.")

    # --- ارزیابی نظم انتشار ---
    if posts_per_week >= 3.0:
        strengths.append(f"نظم انتشار مطلوب ({posts_per_week} پست در هفته) باعث فعال ماندن الگوریتم پیج شده است.")
    else:
        weaknesses.append(f"فراوانی انتشار پایین است ({posts_per_week} پست در هفته)؛ تلاش کنید حداقل ۳ پست در هفته منتشر کنید.")

    # --- ارزیابی کپشن، CTA و هشتگ ---
    if cta_ratio >= 50:
        strengths.append(f"استفاده مناسب از دعوت به اقدام (CTA) در {cta_ratio}% کپشن‌ها برای گرفتن کامنت.")
    else:
        weaknesses.append(f"تنها در {cta_ratio}% کپشن‌ها از مخاطب سوال پرسیده شده؛ پایان هر کپشن یک سوال مشخص بپرسید.")

    if avg_hashtags < 3:
        weaknesses.append("تعداد هشتگ‌های استفاده‌شده کم است؛ از ۴ تا ۶ هشتگ مرتبط با موضوع پیج استفاده کنید.")
    elif avg_caption_len < 60:
        weaknesses.append("کپشن‌ها بیش از حد کوتاه هستند؛ ارائه توضیح کامل‌تر در کپشن به سئوی اینستاگرام کمک می‌کند.")

    # اطمینان از پر بودن لیست‌ها
    if not strengths:
        strengths.append(f"هویت پیج در حوزه «{niche}» مشخص است و پتانسیل بالایی برای رشد ارگانیک دارد.")
    if not weaknesses:
        weaknesses.append("برای حفظ روند صعودی فعلی، روی تست قلاب‌های جدید در ۳ ثانیه اول ریلز تمرکز کنید.")

    # --- انتخاب ایده‌های تولید محتوا متناسب با موضوع پیج ---
    base_ideas = NICHE_CONTENT_IDEAS.get(niche, NICHE_CONTENT_IDEAS["عمومی و تولید محتوا"])
    default_tags = top_hashtags[:3] if top_hashtags else ["#تولید_محتوا", "#اینستاگرام", "#رشد_پیج"]

    content_ideas = []
    for idea in base_ideas:
        content_ideas.append({
            "format": idea["format"],
            "title": idea["title"],
            "hook": idea["hook"],
            "description": idea["description"],
            "hashtags": default_tags,
        })

    # خلاصه وضعیت: فرمت پیشنهادی همان فرمت با بالاترین تعامل میانگین واقعی است
    present_formats = [
        (key, fmt) for key, fmt in formats.items() if fmt.get("count", 0) > 0
    ]
    if present_formats:
        best_fmt_key, best_fmt_info = max(
            present_formats, key=lambda item: item[1].get("avg_engagement", 0)
        )
        best_fmt = FORMAT_LABELS.get(best_fmt_key, best_fmt_key)
    else:
        best_fmt = "ریلز"
    tone_summary = (
        f"پیج در حوزه «{niche}» فعالیت می‌کند و امتیاز سلامت آن {metrics.get('health_score', 0)} از ۱۰۰ است. "
        f"فرمت «{best_fmt}» بیشترین پتانسیل را برای رشد تعامل این پیج دارد. "
        f"(تحلیل‌شده توسط موتور هوشمند داخلی بدون مصرف توکن)"
    )

    return {
        "tone_summary": tone_summary,
        "strengths": strengths[:4],
        "weaknesses": weaknesses[:4],
        "content_ideas": content_ideas,
        "best_posting_time": metrics.get("best_posting_time", "۱۸ تا ۲۱"),
        "fallback_reason": reason or "موتور پشتیبان داخلی فعال است.",
    }