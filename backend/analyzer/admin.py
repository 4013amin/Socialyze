from django.contrib import admin
from .models import AIProviderConfig, InstagramPage, AnalysisReport


@admin.register(AIProviderConfig)
class AIProviderConfigAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "model_name",
        "is_active",
        "force_fallback_mode",
        "total_requests",
        "failed_requests",
        "updated_at",
    )
    list_editable = ("is_active", "force_fallback_mode")
    readonly_fields = ("total_requests", "failed_requests", "last_error", "updated_at")
    fieldsets = (
        ("اطلاعات اتصال", {
            "fields": ("name", "base_url", "api_key", "model_name")
        }),
        ("تنظیمات مدل و وضعیت", {
            "fields": ("temperature", "max_tokens", "timeout_seconds", "is_active", "force_fallback_mode")
        }),
        ("مانیتورینگ و خطاها", {
            "fields": ("total_requests", "failed_requests", "last_error", "updated_at")
        }),
    )


@admin.register(InstagramPage)
class InstagramPageAdmin(admin.ModelAdmin):
    list_display = ("username", "followers_count", "posts_count", "data_source", "last_fetched_at")
    search_fields = ("username", "full_name")


@admin.register(AnalysisReport)
class AnalysisReportAdmin(admin.ModelAdmin):
    list_display = ("page", "health_score", "engagement_rate", "engine_mode", "ai_model_used", "created_at")
    list_filter = ("engine_mode", "created_at")
    search_fields = ("page__username",)