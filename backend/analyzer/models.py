from django.db import models


class AIProviderConfig(models.Model):
   
    name = models.CharField(max_length=100, verbose_name="نام پیکربندی (مثلاً OpenRouter Free)")
    base_url = models.URLField(
        default="https://openrouter.ai/api/v1",
        verbose_name="آدرس پایه API",
        help_text="برای OpenRouter از https://openrouter.ai/api/v1 استفاده کنید."
    )
    api_key = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="کلید API",
        help_text="اگر خالی باشد، از متغیر محیطی OPENROUTER_API_KEY خوانده می‌شود."
    )
    model_name = models.CharField(
        max_length=150,
        default="openrouter/free",
        verbose_name="نام مدل",
        help_text="مثال رایگان: openrouter/free یا google/gemma-4-31b-it:free"
    )
    temperature = models.FloatField(default=0.7, verbose_name="خلاقیت مدل (Temperature)")
    max_tokens = models.IntegerField(default=1500, verbose_name="حداکثر توکن خروجی")
    timeout_seconds = models.IntegerField(default=25, verbose_name="تایم‌اوت درخواست (ثانیه)")

    is_active = models.BooleanField(
        default=False,
        verbose_name="سرویس فعال",
        help_text="با فعال کردن این مورد، سایر سرویس‌ها به‌طور خودکار غیرفعال می‌شوند."
    )
    force_fallback_mode = models.BooleanField(
        default=False,
        verbose_name="فعال‌سازی اجباری حالت پشتیبان (تست بدون AI)",
        help_text="برای دمو یا تست زمان اتمام توکن، این تیک را بزنید."
    )

    # آمار مانیتورینگ در پنل ادمین
    total_requests = models.PositiveIntegerField(default=0, verbose_name="تعداد کل درخواست‌ها")
    failed_requests = models.PositiveIntegerField(default=0, verbose_name="تعداد خطاها")
    last_error = models.TextField(blank=True, verbose_name="آخرین خطای ثبت‌شده")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین بروزرسانی")

    class Meta:
        verbose_name = "تنظیمات هوش مصنوعی"
        verbose_name_plural = "تنظیمات هوش مصنوعی"

    def save(self, *args, **kwargs):
        # اطمینان از اینکه همزمان فقط یک سرویس AI فعال باشد
        if self.is_active:
            AIProviderConfig.objects.exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)

    def __str__(self):
        status = "فعال ✅" if self.is_active else "غیرفعال"
        return f"{self.name} ({self.model_name}) - {status}"


class InstagramPage(models.Model):
    """ذخیره اطلاعات پروفایل و آخرین پست‌های دریافت‌شده جهت کش"""
    username = models.CharField(max_length=100, unique=True, db_index=True)
    full_name = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    profile_pic_url = models.URLField(max_length=500, blank=True)
    followers_count = models.PositiveIntegerField(default=0)
    following_count = models.PositiveIntegerField(default=0)
    posts_count = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)

    # نگهداری لیست پست‌های اخیر در قالب JSON برای رسم نمودارها و کش
    posts_snapshot = models.JSONField(default=list)
    data_source = models.CharField(
        max_length=30,
        default="live",
        help_text="live یا demo_snapshot"
    )
    identity_verified = models.BooleanField(default=False)
    last_fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "پیج اینستاگرام"
        verbose_name_plural = "پیج‌های اینستاگرام"

    def __str__(self):
        return f"@{self.username}"


class AnalysisReport(models.Model):
    """گزارش نهایی تحلیل پیج (هم برای داشبورد و هم تاریخچه)"""
    ENGINE_CHOICES = [
        ("ai", "هوش مصنوعی (AI Mode)"),
        ("fallback", "موتور داخلی (Fallback Mode)"),
    ]

    page = models.ForeignKey(
        InstagramPage,
        on_delete=models.CASCADE,
        related_name="reports"
    )
    health_score = models.PositiveSmallIntegerField(default=0)
    engagement_rate = models.FloatField(default=0.0)
    avg_likes = models.FloatField(default=0.0)
    avg_comments = models.FloatField(default=0.0)
    posting_frequency = models.CharField(max_length=100, blank=True)

    engine_mode = models.CharField(max_length=20, choices=ENGINE_CHOICES, default="ai")
    ai_model_used = models.CharField(max_length=150, blank=True)

    # دیتای کامل نمودارها و آمار تفکیکی
    metrics_data = models.JSONField(default=dict)
    # نقاط قوت، ضعف، تحلیل لحن، ایده‌های محتوا و بهترین زمان پست‌گذاری
    insights_data = models.JSONField(default=dict)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "گزارش تحلیل"
        verbose_name_plural = "گزارش‌های تحلیل"

    def __str__(self):
        return f"@{self.page.username} | Score: {self.health_score} | {self.engine_mode}"