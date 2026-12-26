import re

from analyzer.models import InstagramPage
from analyzer.services.metrics_engine import _detect_niche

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
            "description": "فرآیند آماده‌سازی یک سفارش را نشان بدهید و از مخاطب بپرسید دیدن کدام مرحله برایش مفیدتر است.",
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
            "description": "مسیر را در چند گام کوتاه توضیح دهید و در اسلاید آخر یک منبع یا تمرین برای ادامه معرفی کنید.",
        },
        {
            "format": "تک‌عکس",
            "title": "نظرسنجی و مقایسه دو فناوری محبوب",
            "hook": "تیم A یا تیم B؟ توی کامنت‌ها دلیلش رو بنویس!",
            "description": "دو گزینه را با معیارهای روشن مقایسه کنید و از مخاطب بخواهید انتخابش را همراه دلیل بنویسد.",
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
            "description": "یک روش ساده را مرحله‌به‌مرحله نشان دهید و از مخاطب بخواهید نتیجه یا نسخهٔ خودش را به اشتراک بگذارد.",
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
            "description": "یک تجربهٔ واقعی را با مسئله، تصمیم و نتیجه روایت کنید و در پایان از مخاطب دربارهٔ تجربهٔ مشابهش بپرسید.",
        },
    ],
}


def run_fallback_analysis(page: InstagramPage, metrics: dict, reason: str = "") -> dict:
    """
    موتور تحلیلگر داخلی بدون نیاز به هوش مصنوعی (Rule-Based + Niche Templates)
    """
    if metrics.get("data_available") is False:
        context = metrics.get("recommendation_context") or {}
        context_captions = context.get("captions", [])
        context_bio = context.get("bio", "")
        niche = _detect_niche(context_bio, context_captions) if context else "عمومی و تولید محتوا"
        has_topic_signal = niche != "عمومی و تولید محتوا"
        bio_phrase = ""
        if context_bio and not has_topic_signal:
            clean_bio = re.sub(r"https?://\S+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|@\w+", " ", context_bio)
            clean_bio = re.sub(r"\s+", " ", clean_bio).strip()
            bio_phrase = next(
                (
                    part.strip(" .،؛|/\\-–—")[:72]
                    for part in re.split(r"[|/\\\n•؛]", clean_bio)
                    if len(part.strip(" .،؛|/\\-–—")) >= 4
                    and re.search(r"[A-Za-z\u0600-\u06FF]{3}", part)
                ),
                "",
            )
        idea_templates = NICHE_CONTENT_IDEAS.get(
            niche if has_topic_signal else "عمومی و تولید محتوا",
            NICHE_CONTENT_IDEAS["عمومی و تولید محتوا"],
        )
        if context and has_topic_signal:
            content_ideas = [
                {
                    **idea,
                    "hashtags": ["#ایده_محتوا", "#تولید_محتوا"],
                }
                for idea in idea_templates
            ]
            summary = (
                f"آمار زنده در دسترس نیست و عملکرد پیج قابل سنجش نیست. از روی موضوع‌های دیده‌شده در "
                f"اطلاعات ذخیره‌شدهٔ قبلی، حوزهٔ احتمالی «{niche}» تشخیص داده شد؛ این برداشت فقط برای پیشنهاد ایده است."
            )
            weaknesses = ["برای سنجش عملکرد فعلی، دریافت آمار و پست‌های تازه لازم است."]
            basis = "historical_content" if has_topic_signal else "limited_historical_content"
        elif bio_phrase:
            content_ideas = [
                {
                    "format": "ریلز",
                    "title": f"یک نکتهٔ کاربردی دربارهٔ «{bio_phrase}»",
                    "hook": f"اگر دربارهٔ «{bio_phrase}» سؤال داری، این نکته رو از دست نده.",
                    "description": "یک نکتهٔ مشخص و قابل اجرا را با یک مثال واقعی توضیح بده؛ موضوع از بیوی ذخیره‌شده برداشته شده و بهتر است پیش از انتشار با فعالیت فعلی پیج تطبیق داده شود.",
                    "hashtags": ["#ایده_محتوا", "#آموزش"],
                },
                {
                    "format": "اسلایدی",
                    "title": f"چک‌لیست کوتاه برای «{bio_phrase}»",
                    "hook": "این چند قدم رو ذخیره کن تا بعداً راحت‌تر برگردی.",
                    "description": "سه تا پنج قدم یا نکتهٔ پایه دربارهٔ موضوع نوشته‌شده در بیو را مرتب کن و در پایان یک سؤال مشخص برای گرفتن تجربه‌های واقعی مخاطبان بگذار.",
                    "hashtags": ["#چک_لیست", "#ایده_محتوا"],
                },
                {
                    "format": "ریلز",
                    "title": f"یک باور رایج دربارهٔ «{bio_phrase}» را بررسی کن",
                    "hook": "این چیزی که دربارهٔ این موضوع شنیدی همیشه درست نیست…",
                    "description": "یک ادعای رایج و قابل بررسی دربارهٔ موضوع بیو انتخاب کن، شواهد یا تجربهٔ خودت را نشان بده و اگر مطمئن نیستی آن را به‌عنوان سؤال مطرح کن.",
                    "hashtags": ["#پرسش_و_پاسخ", "#تولید_محتوا"],
                },
            ]
            summary = (
                "آمار زنده در دسترس نیست و عملکرد پیج قابل سنجش نیست. ایده‌ها از یک عبارت بیوی ذخیره‌شدهٔ قبلی "
                "الهام گرفته‌اند؛ چون پست‌های اخیر موجود نیستند، موضوع‌ها باید پیش از انتشار با فعالیت فعلی پیج تطبیق داده شوند."
            )
            weaknesses = ["فقط بیوی قبلی در دسترس است؛ برای تحلیل دقیق‌تر محتوا، چند پست تازه لازم است."]
            basis = "historical_bio_only"
        else:
            content_ideas = [
                {
                    "format": "ریلز",
                    "title": "یک نکته کوتاه و کاربردی از موضوع پیجت",
                    "hook": "این نکته ساده می‌تونه وقتت رو ذخیره کنه…",
                    "description": "یک مسئله واقعی و پرتکرار در حوزه کاری خودت را در کمتر از ۴۵ ثانیه توضیح بده و راه‌حل را مرحله‌به‌مرحله نشان بده.",
                    "hashtags": ["#ایده_محتوا", "#آموزش"],
                },
                {
                    "format": "اسلایدی",
                    "title": "چک‌لیست شروع برای مخاطب تازه‌وارد",
                    "hook": "اگر تازه می‌خوای شروع کنی، این چک‌لیست رو ذخیره کن.",
                    "description": "۵ قدم ابتدایی مرتبط با موضوع پیجت را در اسلایدهای کوتاه بنویس و در اسلاید آخر یک پرسش مشخص مطرح کن.",
                    "hashtags": ["#چک_لیست", "#ایده_محتوا"],
                },
                {
                    "format": "ریلز",
                    "title": "پاسخ تصویری به یک سؤال پرتکرار",
                    "hook": "جواب کوتاه این سؤال رو خیلی‌ها می‌خوان بدونن…",
                    "description": "یکی از سؤال‌های واقعی مخاطبانت را انتخاب کن، پاسخ روشن بده و از آن‌ها بخواه سؤال بعدی را در دیدگاه‌ها بنویسند.",
                    "hashtags": ["#پرسش_و_پاسخ", "#تعامل"],
                },
            ]
            summary = (
                "اطلاعات زنده در دسترس نیست و دادهٔ ذخیره‌شده هم موضوع روشنی برای ایده‌پردازی نشان نمی‌دهد؛ "
                "بنابراین حوزه، لحن و عملکرد پیج را حدس نمی‌زنیم و ایده‌های زیر عمومی‌اند."
                if context else
                "به اطلاعات و محتوای قابل اتکای پیج دسترسی نداریم؛ بنابراین حوزه، لحن و عملکرد آن را حدس نمی‌زنیم. "
                "ایده‌های زیر قالب‌های عمومی‌اند و با ارائهٔ بیو یا چند کپشن می‌توان آن‌ها را دقیق‌تر کرد."
            )
            weaknesses = [
                "برای پیشنهاد اختصاصی، بیو یا چند پست اخیر پیج لازم است."
                if not context else "برای پیشنهاد اختصاصی‌تر، بیوی خوانا یا چند کپشن ذخیره‌شده لازم است."
            ]
            basis = "limited_historical_content" if context else "generic_templates"

        return {
            "tone_summary": summary,
            "strengths": [],
            "weaknesses": weaknesses,
            "content_ideas": content_ideas,
            "best_posting_time": "از داده‌های موجود قابل تعیین نیست",
            "analysis_basis": basis,
            # One saved bio/caption sample is insufficient to rate confidence as medium.
            "confidence": "low",
            "fallback_reason": reason or "داده اینستاگرام در دسترس نبود؛ پیشنهادها بر پایهٔ محتوای محدود یا قالب عمومی‌اند.",
        }

    er = metrics.get("engagement_rate", 0.0)
    posts_per_week = metrics.get("posts_per_week", 0.0)
    health_score = metrics.get("health_score", 0)
    avg_likes = metrics.get("avg_likes", 0.0)
    avg_comments = metrics.get("avg_comments", 0.0)
    content_stats = metrics.get("content_stats", {})
    cta_ratio = content_stats.get("cta_ratio", 0.0)
    avg_hashtags = content_stats.get("avg_hashtags", 0.0)
    avg_caption_len = content_stats.get("avg_caption_length", 0.0)
    top_hashtags = content_stats.get("top_hashtags", [])
    niche = metrics.get("detected_niche", "عمومی و تولید محتوا")

    format_rows = [
        row
        for row in metrics.get("charts", {}).get("format_distribution", [])
        if row.get("count", 0) > 0
    ]
    formats = {row["key"]: row for row in format_rows}
    best_format = max(format_rows, key=lambda row: row.get("avg_engagement", 0)) if format_rows else None
    weakest_format = (
        min(format_rows, key=lambda row: row.get("avg_engagement", 0))
        if len(format_rows) > 1
        else None
    )
    reels_pct = formats.get("reel", {}).get("percentage", 0.0)
    carousel_pct = formats.get("carousel", {}).get("percentage", 0.0)

    posts = list(page.posts_snapshot or [])
    sampled = len(posts)

    def _score(post: dict) -> float:
        return float(post.get("likes", 0)) + float(post.get("comments", 0)) * 2

    top_post = max(posts, key=_score) if posts else None
    weakest_post = min(posts, key=_score) if posts else None

    strengths = []
    weaknesses = []

    # --- ارزیابی نرخ تعامل ---
    if er >= 3.0:
        strengths.append(
            f"نرخ تعامل {er}٪ با میانگین {avg_likes} لایک و {avg_comments} کامنت روی {sampled} پست نمونه، "
            "نشان‌دهندهٔ ارتباط خوب مخاطب با محتواست."
        )
    elif er >= 1.5:
        strengths.append(
            f"نرخ تعامل {er}٪ در محدودهٔ قابل قبول است (میانگین {avg_likes} لایک و {avg_comments} کامنت)."
        )
    else:
        weaknesses.append(
            f"نرخ تعامل {er}٪ است و پایین به نظر می‌رسد؛ محتوای تعاملی‌تر و قلاب قوی‌تر در ثانیه‌های ابتدایی می‌تواند مؤثرتر باشد."
        )

    # --- ارزیابی فرمت محتوا ---
    if reels_pct >= 35:
        strengths.append(f"ریلز {reels_pct}٪ از {sampled} پست نمونه را تشکیل می‌دهد و قالب مناسبی برای دیده‌شدن است.")
    else:
        weaknesses.append(
            f"سهم ریلز از نمونه {reels_pct}٪ است؛ می‌توانید چند ریلز کوتاه را آزمایش و نتیجه را با قالب‌های دیگر مقایسه کنید."
        )

    if carousel_pct >= 20:
        strengths.append(f"پست‌های اسلایدی {carousel_pct}٪ از نمونه را می‌سازند؛ برای محتوای آموزشی و ذخیره‌شدنی مفید است.")
    else:
        weaknesses.append("سهم اسلایدی در نمونه پایین است؛ یک محتوای آموزشی اسلایدی را کنار قالب‌های فعلی آزمایش کنید.")

    if best_format and weakest_format and best_format["avg_engagement"] > weakest_format["avg_engagement"]:
        strengths.append(
            f"در نمونه، قالب «{best_format['name']}» با میانگین {best_format['avg_engagement']} تعامل در پست، "
            f"بهتر از «{weakest_format['name']}» ({weakest_format['avg_engagement']}) عمل کرده است؛ "
            "این نتیجه با {sampled} پست یک سرنخ قابل آزمایش است، نه یک قانون قطعی."
        )
    if weakest_format and best_format and weakest_format["avg_engagement"] < best_format["avg_engagement"]:
        weaknesses.append(
            f"قالب «{weakest_format['name']}» در نمونه کم‌بازده‌تر بوده؛ ساختار یا موضوع آن را تغییر دهید یا برای مدتی روی «{best_format['name']}» تمرکز کنید."
        )

    # --- ارزیابی نظم انتشار ---
    if posts_per_week >= 3.0:
        strengths.append(f"در بازهٔ نمونه‌برداری، میانگین انتشار حدود {posts_per_week} پست در هفته بوده است.")
    else:
        weaknesses.append(
            f"میانگین انتشار حدود {posts_per_week} پست در هفته است؛ یک برنامهٔ پایدارتر می‌تواند به دیده‌شدن پیج کمک کند."
        )

    # --- ارزیابی کپشن، CTA و هشتگ ---
    if cta_ratio >= 50:
        strengths.append(f"در {cta_ratio}٪ کپشن‌ها از مخاطب دعوت به اقدام شده است؛ این کار تعامل را بالا می‌برد.")
    else:
        weaknesses.append(f"فقط در {cta_ratio}٪ کپشن‌ها دعوت به اقدام دیده می‌شود؛ در پایان هر کپشن یک سؤال مشخص بپرسید.")

    if avg_hashtags < 3:
        weaknesses.append(f"میانگین هشتگ‌ها {avg_hashtags} است؛ استفاده از ۴ تا ۶ هشتگ مرتبط می‌تواند به دسترسی بیشتر کمک کند.")
    elif avg_caption_len < 60:
        weaknesses.append(f"میانگین طول کپشن‌ها {avg_caption_len} کاراکتر است؛ توضیح کامل‌تر در کپشن می‌تواند مفیدتر باشد.")

    if top_post and sampled >= 3:
        strengths.append(
            f"پربازده‌ترین پست نمونه ({top_post.get('likes', 0)} لایک و {top_post.get('comments', 0)} کامنت) "
            f"در قالب «{FORMAT_LABELS.get(top_post.get('type'), 'پست')}» منتشر شده است؛ الگوی آن را می‌توان در چند پست بعدی تکرار کرد."
        )

    # اطمینان از پر بودن لیست‌ها
    if not strengths:
        strengths.append(f"هویت پیج در حوزه «{niche}» مشخص است و پتانسیل رشد ارگانیک دارد.")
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

    best_fmt = best_format["name"] if best_format else "ریلز"
    tone_summary = (
        f"پیج @{page.username} در حوزه «{niche}» با {page.followers_count} فالوور و {page.posts_count} پست فعالیت می‌کند. "
        f"روی {sampled} پست اخیر، نرخ تعامل {er}٪ (میانگین {avg_likes} لایک و {avg_comments} کامنت) و آهنگ انتشار {posts_per_week} پست در هفته محاسبه شد "
        f"و امتیاز سلامت از ۱۰۰ برابر {health_score} است. «{best_fmt}» بیشترین تعامل را در این نمونه داشته و "
        f"بهترین زمان پیشنهادی انتشار «{metrics.get('best_posting_time', '۱۸ تا ۲۱')}» است. "
        "این تحلیل بر پایهٔ نمونهٔ پست‌های اخیر و موتور قواعد داخلی تهیه شده است و تضمین‌کنندهٔ نتیجهٔ آینده نیست."
    )

    return {
        "tone_summary": tone_summary,
        "strengths": strengths[:4],
        "weaknesses": weaknesses[:4],
        "content_ideas": content_ideas,
        "best_posting_time": metrics.get("best_posting_time", "۱۸ تا ۲۱"),
        "analysis_basis": "metrics_snapshot",
        "confidence": "high" if sampled >= 8 else ("medium" if sampled >= 4 else "low"),
        "fallback_reason": reason or "موتور پشتیبان داخلی فعال است.",
    }
