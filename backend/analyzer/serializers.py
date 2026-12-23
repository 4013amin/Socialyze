from rest_framework import serializers
from .models import InstagramPage, AnalysisReport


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
