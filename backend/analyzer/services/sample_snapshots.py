from datetime import datetime, timedelta, timezone


def _days_ago(days: int, hour: int = 19):
    dt = datetime.now(timezone.utc) - timedelta(days=days)
    return dt.replace(hour=hour, minute=15, second=0, microsecond=0).isoformat()


SAMPLE_SNAPSHOTS = {
    "digikala": {
        "username": "digikala",
        "full_name": "دیجی‌کالا | Digikala",
        "bio": "بزرگ‌ترین فروشگاه آنلاین ایران 🛒 بررسی گجت‌ها، تخفیف‌های روزانه و معرفی محصولات جدید. لینک خرید در بیو 👇",
        "profile_pic_url": "https://ui-avatars.com/api/?name=DK&background=EF394E&color=fff&size=256",
        "followers_count": 4200000,
        "following_count": 18,
        "posts_count": 6420,
        "is_verified": True,
        "posts": [
            {"shortcode": "dk_01", "type": "reel", "likes": 48500, "comments": 1420, "caption": "مقایسه گوشی جدید و پرچمدار امسال! به نظرت کدوم ارزش خرید بیشتری داره؟ توی کامنت بگو 👇 #دیجیکالا #موبایل #تکنولوژی #بررسی_تخصصی", "hashtags": ["دیجیکالا", "موبایل", "تکنولوژی", "بررسی_تخصصی"], "timestamp": _days_ago(1, 19)},
            {"shortcode": "dk_02", "type": "carousel", "likes": 31200, "comments": 640, "caption": "۵ گجت کاربردی زیر ۱ میلیون تومان که کارتو راحت می‌کنن! اسلاید آخر رو حتماً ببین و ذخیره کن 🔖 #گجت #خرید_آنلاین #لوازم_جانبی", "hashtags": ["گجت", "خرید_آنلاین", "لوازم_جانبی"], "timestamp": _days_ago(3, 20)},
            {"shortcode": "dk_03", "type": "reel", "likes": 62100, "comments": 2150, "caption": "آنباکسینگ سریع محصول جدید! آیا حاضری بابتش هزینه کنی؟ 🤔 #آنباکسینگ #تکنولوژی #فروشگاه", "hashtags": ["آنباکسینگ", "تکنولوژی", "فروشگاه"], "timestamp": _days_ago(5, 18)},
            {"shortcode": "dk_04", "type": "image", "likes": 19400, "comments": 310, "caption": "شروع جشنواره تخفیف آخر هفته فقط تا فردا شب! #تخفیف #دیجیکالا", "hashtags": ["تخفیف", "دیجیکالا"], "timestamp": _days_ago(7, 17)},
            {"shortcode": "dk_05", "type": "reel", "likes": 53800, "comments": 1780, "caption": "تست مقاومت هندزفری ضدآب توی شرایط واقعی! نتیجه رو باور نمی‌کنی 🔥 #هندزفری #تست_محصول #گجت", "hashtags": ["هندزفری", "تست_محصول", "گجت"], "timestamp": _days_ago(9, 20)},
            {"shortcode": "dk_06", "type": "carousel", "likes": 28900, "comments": 520, "caption": "راهنمای کامل انتخاب لپ‌تاپ دانشجویی در سال جدید 💻 برای دوستت بفرست! #لپتاپ #دانشجویی #مشاوره_خرید", "hashtags": ["لپتاپ", "دانشجویی", "مشاوره_خرید"], "timestamp": _days_ago(11, 19)},
            {"shortcode": "dk_07", "type": "reel", "likes": 44200, "comments": 990, "caption": "یه ترفند باحال برای افزایش عمر باتری گوشی که خیلیا نمی‌دونن ⚡ #ترفند #موبایل #آموزش", "hashtags": ["ترفند", "موبایل", "آموزش"], "timestamp": _days_ago(14, 18)},
            {"shortcode": "dk_08", "type": "image", "likes": 17500, "comments": 240, "caption": "کدوم رنگش قشنگ‌تره؟ ۱ یا ۲؟ #فروشگاه_آنلاین #دیجیکالا", "hashtags": ["فروشگاه_آنلاین", "دیجیکالا"], "timestamp": _days_ago(16, 15)},
            {"shortcode": "dk_09", "type": "reel", "likes": 59000, "comments": 1950, "caption": "پشت صحنه آماده‌سازی هزاران سفارش در مرکز پردازش 📦❤️ #پشت_صحنه #دیجیکالا #ارسال_سریع", "hashtags": ["پشت_صحنه", "دیجیکالا", "ارسال_سریع"], "timestamp": _days_ago(18, 20)},
            {"shortcode": "dk_10", "type": "carousel", "likes": 33400, "comments": 710, "caption": "۶ اشتباه رایج موقع خرید هدفون که نباید انجام بدی! ذخیره کن لازمت می‌شه #هدفون #راهنمای_خرید", "hashtags": ["هدفون", "راهنمای_خرید"], "timestamp": _days_ago(21, 19)},
        ],
    },
    "tech_iran": {
        "username": "tech_iran",
        "full_name": "تک ایران | اخبار هوش مصنوعی و برنامه‌نویسی",
        "bio": "آموزش برنامه‌نویسی، معرفی ابزارهای AI و بررسی دنیای تکنولوژی 💻🤖 هر روز با یک نکته کاربردی",
        "profile_pic_url": "https://ui-avatars.com/api/?name=TI&background=6366F1&color=fff&size=256",
        "followers_count": 85000,
        "following_count": 210,
        "posts_count": 430,
        "is_verified": False,
        "posts": [
            {"shortcode": "ti_01", "type": "reel", "likes": 5200, "comments": 310, "caption": "۳ ابزار هوش مصنوعی رایگان که کار برنامه‌نویس‌ها رو ۱۰ برابر سریع‌تر می‌کنه! کدوم رو استفاده کردی؟ 👇 #هوش_مصنوعی #برنامه_نویسی #AI", "hashtags": ["هوش_مصنوعی", "برنامه_نویسی", "AI"], "timestamp": _days_ago(2, 20)},
            {"shortcode": "ti_02", "type": "carousel", "likes": 4100, "comments": 195, "caption": "نقشه راه یادگیری Django و React در سال ۲۰۲۶ (اسلایدها رو ذخیره کن!) 🚀 #جنگو #ری_اکت #بک_اند #فرانت_اند", "hashtags": ["جنگو", "ری_اکت", "بک_اند", "فرانت_اند"], "timestamp": _days_ago(4, 19)},
            {"shortcode": "ti_03", "type": "reel", "likes": 6800, "comments": 420, "caption": "پروژه دانشگاهی چی بسازیم که هم رزومه بشه هم استاد خوشش بیاد؟ نظرت رو بنویس! #پروژه_دانشجویی #کدنویسی", "hashtags": ["پروژه_دانشجویی", "کدنویسی"], "timestamp": _days_ago(7, 21)},
            {"shortcode": "ti_04", "type": "image", "likes": 1950, "comments": 75, "caption": "فرق بین REST API و GraphQL به زبان خیلی ساده #API #توسعه_وب", "hashtags": ["API", "توسعه_وب"], "timestamp": _days_ago(10, 18)},
            {"shortcode": "ti_05", "type": "carousel", "likes": 3900, "comments": 180, "caption": "۵ سایت رایگان برای طراحی UI بدون نیاز به دانش گرافیک 🎨 #طراحی_سایت #فیگما #UIUX", "hashtags": ["طراحی_سایت", "فیگما", "UIUX"], "timestamp": _days_ago(13, 20)},
            {"shortcode": "ti_06", "type": "reel", "likes": 7100, "comments": 490, "caption": "چطور خطاهای پایتون رو مثل یک حرفه‌ای دیباگ کنیم؟ 🐍 #پایتون #آموزش_پایتون", "hashtags": ["پایتون", "آموزش_پایتون"], "timestamp": _days_ago(16, 19)},
            {"shortcode": "ti_07", "type": "image", "likes": 1600, "comments": 48, "caption": "کدوم ادیتور رو ترجیح میدی؟ VS Code یا Cursor؟ #برنامه_نویس", "hashtags": ["برنامه_نویس"], "timestamp": _days_ago(20, 16)},
            {"shortcode": "ti_08", "type": "reel", "likes": 5600, "comments": 280, "caption": "ساخت ربات تحلیلگر با پایتون فقط در ۵۰ خط کد! 🤖 #هوش_مصنوعی #پایتون", "hashtags": ["هوش_مصنوعی", "پایتون"], "timestamp": _days_ago(23, 20)},
        ],
    },
    "coffee_art": {
        "username": "coffee_art",
        "full_name": "کافه آرت | باریستا و قهوه تخصصی",
        "bio": "هنر لاته آرت، آموزش دم‌آوری قهوه موج سوم و معرفی بهترین قهوه‌های تخصصی ☕✨ تهران، خیابان فرشته",
        "profile_pic_url": "https://ui-avatars.com/api/?name=CA&background=92400E&color=fff&size=256",
        "followers_count": 32000,
        "following_count": 410,
        "posts_count": 215,
        "is_verified": False,
        "posts": [
            {"shortcode": "ca_01", "type": "reel", "likes": 2450, "comments": 115, "caption": "ریختن لاته آرت قو در ۳۰ ثانیه ☕✨ شما لاته دوست دارید یا آمریکانو؟ #لاته_آرت #کافه #باریستا", "hashtags": ["لاته_آرت", "کافه", "باریستا"], "timestamp": _days_ago(2, 18)},
            {"shortcode": "ca_02", "type": "image", "likes": 920, "comments": 24, "caption": "صبح بخیر با عطر اسپرسو تازه ☀️ #قهوه #اسپرسو", "hashtags": ["قهوه", "اسپرسو"], "timestamp": _days_ago(6, 10)},
            {"shortcode": "ca_03", "type": "image", "likes": 880, "comments": 19, "caption": "منوی جدید پاییزی آماده شد! #کافه_گردی", "hashtags": ["کافه_گردی"], "timestamp": _days_ago(11, 14)},
            {"shortcode": "ca_04", "type": "carousel", "likes": 1450, "comments": 68, "caption": "چرا قهوه‌ات توی خونه تلخ می‌شه؟ این ۴ نکته رو رعایت کن! #دم_آوری_قهوه #آموزش_قهوه #باریستا", "hashtags": ["دم_آوری_قهوه", "آموزش_قهوه", "باریستا"], "timestamp": _days_ago(15, 19)},
            {"shortcode": "ca_05", "type": "reel", "likes": 2890, "comments": 142, "caption": "صدای آسیاب و عصاره‌گیری اسپرسو دبل (ASMR) 🎧☕ #ASMR #اسپرسو #کافه", "hashtags": ["ASMR", "اسپرسو", "کافه"], "timestamp": _days_ago(20, 18)},
            {"shortcode": "ca_06", "type": "image", "likes": 760, "comments": 15, "caption": "آخر هفته منتظرتونیم.", "hashtags": [], "timestamp": _days_ago(26, 17)},
        ],
    },
}