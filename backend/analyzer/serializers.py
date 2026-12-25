from rest_framework import serializers
from .models import InstagramPage, AnalysisReport, AIProviderConfig


class AnalyzeRequestSerializer(serializers.Serializer):
    target = serializers.CharField(max_length=255)
    force_refresh = serializers.BooleanField(default=False)
    simulate_fallback = serializers.BooleanField(default=False)


class InstagramPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstagramPage
        fields = [
            "username",
            "full_name",
            "bio",
            "profile_pic_url",
            "followers_count",
            "following_count",
            "posts_count",
            "is_verified",
            "data_source",
            "last_fetched_at",
        ]


class AnalysisReportSerializer(serializers.ModelSerializer):
    page = InstagramPageSerializer(read_only=True)

    class Meta:
        model = AnalysisReport
        fields = [
            "id",
            "page",
            "health_score",
            "engagement_rate",
            "avg_likes",
            "avg_comments",
            "posting_frequency",
            "engine_mode",
            "ai_model_used",
            "metrics_data",
            "insights_data",
            "created_at",
        ]


class HistoryItemSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="page.username", read_only=True)
    full_name = serializers.SerializerMethodField()
    profile_pic_url = serializers.CharField(source="page.profile_pic_url", read_only=True)
    data_available = serializers.SerializerMethodField()

    def get_data_available(self, obj):
        return obj.metrics_data.get("data_available", True)

    def get_full_name(self, obj):
        if not self.get_data_available(obj):
            return ""
        return obj.page.full_name

    class Meta:
        model = AnalysisReport
        fields = [
            "id",
            "username",
            "full_name",
            "profile_pic_url",
            "data_available",
            "health_score",
            "engagement_rate",
            "engine_mode",
            "ai_model_used",
            "created_at",
        ]


class AIConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIProviderConfig
        fields = [
            "id",
            "name",
            "base_url",
            "api_key",
            "model_name",
            "temperature",
            "max_tokens",
            "timeout_seconds",
            "is_active",
            "force_fallback_mode",
            "total_requests",
            "failed_requests",
            "last_error",
        ]
        extra_kwargs = {
            "api_key": {"required": False, "allow_blank": True},
        }

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Never expose credentials through the settings API.
        data["api_key"] = ""
        key = (instance.api_key or "").strip()
        data["api_key_configured"] = bool(
            key and "•" not in key and key.lower() not in {"configured", "your-openrouter-api-key-here"}
        )
        return data

    def validate_api_key(self, value):
        return value.strip()
