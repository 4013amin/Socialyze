import os
import re

from django.shortcuts import render

# Create your views here.
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AIProviderConfig, AnalysisReport, InstagramPage
from .serializers import (
    AnalyzeRequestSerializer,
    AnalysisReportSerializer,
    HistoryItemSerializer,
    AIConfigSerializer,
)
from .services.instagram_collector import CollectorError, extract_username, get_instagram_page_data
from .services.metrics_engine import calculate_page_metrics
from .services.ai_analyzer import (
    analyze_with_ai_or_fallback,
    _get_config_api_key,
    test_ai_provider_connection,
)


class AnalyzePageView(APIView):
    """POST /api/analyze/ : دریافت آدرس پیج، محاسبه آمار و تحلیل با AI یا Fallback"""

    def post(self, request):
        serializer = AnalyzeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target = serializer.validated_data["target"]
        force_refresh = serializer.validated_data["force_refresh"]
        simulate_fallback = serializer.validated_data["simulate_fallback"]

        data_error = ""
        try:
            page = get_instagram_page_data(target, force_refresh=True)
            analysis_page = page
        except CollectorError as err:
            data_error = str(err)
            username = extract_username(target)
            # Persist an empty current snapshot so an older profile cannot leak into
            # this failed live request or appear as the result of this analysis.
            page, _ = InstagramPage.objects.update_or_create(
                username=username,
                defaults={
                    "full_name": "",
                    "bio": "",
                    "profile_pic_url": "",
                    "followers_count": 0,
                    "following_count": 0,
                    "posts_count": 0,
                    "is_verified": False,
                    "posts_snapshot": [],
                    "data_source": "unavailable",
                    "identity_verified": False,
                },
            )
            analysis_page = InstagramPage(
                pk=page.pk,
                username=username,
                full_name="",
                bio="",
                profile_pic_url="",
                followers_count=0,
                following_count=0,
                posts_count=0,
                is_verified=False,
                posts_snapshot=[],
                data_source="unavailable",
                identity_verified=False,
            )

        # محاسبه آمار و نمودارها
        metrics = calculate_page_metrics(analysis_page)
        metrics["data_available"] = not bool(data_error)
        metrics["recommendation_context"] = None

        # تحلیل هوشمند با AI یا موتور جایگزین Fallback
        insights, engine_mode, model_used = analyze_with_ai_or_fallback(
            page=analysis_page,
            metrics=metrics,
            simulate_fallback=simulate_fallback,
        )
        if data_error:
            insights["data_warning"] = (
                "اطلاعات زندهٔ اینستاگرام دریافت نشد؛ آمار و پیشنهادهای اختصاصی این گزارش قابل اتکا نیستند. "
                f"علت: {data_error}"
            )
            if engine_mode == "fallback":
                insights["fallback_reason"] = f"{insights.get('fallback_reason', '')} {data_error}".strip()

        # ذخیره گزارش جدید در دیتابیس
        report = AnalysisReport.objects.create(
            page=page,
            health_score=metrics["health_score"],
            engagement_rate=metrics["engagement_rate"],
            avg_likes=metrics["avg_likes"],
            avg_comments=metrics["avg_comments"],
            posting_frequency=metrics["posting_frequency_text"],
            engine_mode=engine_mode,
            ai_model_used=model_used,
            metrics_data={key: value for key, value in metrics.items() if key != "recommendation_context"},
            insights_data=insights,
        )
        if data_error:
            report.page = analysis_page
            report.save(update_fields=["page"])

        return Response(AnalysisReportSerializer(report).data, status=status.HTTP_201_CREATED)


class ReportHistoryView(APIView):
    """GET /api/history/ : لیست ۲۰ گزارش اخیر"""

    def get(self, request):
        reports = AnalysisReport.objects.select_related("page").all()[:20]
        return Response(HistoryItemSerializer(reports, many=True).data)


class ReportDetailView(APIView):
    """GET /api/reports/<id>/ : مشاهده مجدد یک گزارش کامل"""

    def get(self, request, pk):
        report = AnalysisReport.objects.select_related("page").filter(pk=pk).first()
        if not report:
            return Response({"detail": "گزارش مورد نظر پیدا نشد."}, status=status.HTTP_404_NOT_FOUND)
        return Response(AnalysisReportSerializer(report).data)


class AIStatusView(APIView):
    """GET /api/status/ : نمایش وضعیت سرویس AI فعال (بدون افشای کلید)"""

    def get(self, request):
        config = AIProviderConfig.objects.filter(is_active=True).first()
        if not config:
            return Response({
                "configured": False,
                "provider_name": "None",
                "model_name": "internal-rule-engine",
                "force_fallback_mode": True,
                "last_error_status_code": None,
            })
        error_code = re.search(r"(?:Error code:\s*|status(?:_code)?[=: ]+|پاسخ\s+)(\d{3})", config.last_error or "", re.I)
        _, key_source = _get_config_api_key(config)
        has_api_key = bool(key_source)
        return Response({
            "configured": True,
            "provider_name": config.name,
            "model_name": config.model_name,
            "force_fallback_mode": config.force_fallback_mode,
            "api_key_source": key_source,
            "api_key_configured": has_api_key,
            "api_connection_error": "HTTPS با سرویس مدل برقرار نشد" in (config.last_error or ""),
            "total_requests": config.total_requests,
            "failed_requests": config.failed_requests,
            "last_error_status_code": int(error_code.group(1)) if error_code else None,
        })


class AIConfigView(APIView):
    """GET /api/ai-config/ : لیست کانفیگ‌ها | POST/PUT : آپدیت کانفیگ فعال"""

    def get(self, request):
        configs = AIProviderConfig.objects.all()
        return Response(AIConfigSerializer(configs, many=True).data)

    def post(self, request):
        """ایجاد یا آپدیت کانفیگ جدید"""
        serializer = AIConfigSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def put(self, request):
        """Update a selected provider configuration or the current active one."""
        config_id = request.data.get("id")
        config = (
            AIProviderConfig.objects.filter(pk=config_id).first()
            if config_id else AIProviderConfig.objects.filter(is_active=True).first()
        )
        if not config:
            return Response({"detail": "هیچ کانفیگ فعالی وجود ندارد."}, status=status.HTTP_404_NOT_FOUND)
        serializer = AIConfigSerializer(config, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if any(field in serializer.validated_data for field in ("api_key", "model_name", "base_url")):
            config.last_error = ""
            config.save(update_fields=["last_error", "updated_at"])
        return Response(serializer.data)


class AIConfigTestView(APIView):
    """POST /api/ai-config/test/ : test a saved connection with one short request."""

    def post(self, request):
        config_id = request.data.get("id")
        config = AIProviderConfig.objects.filter(pk=config_id).first() if config_id else None
        if not config:
            return Response({"success": False, "detail": "اتصال مورد نظر پیدا نشد."}, status=status.HTTP_404_NOT_FOUND)
        success, detail = test_ai_provider_connection(config)
        if not success:
            config.failed_requests += 1
            config.last_error = detail
            config.save(update_fields=["failed_requests", "last_error", "updated_at"])
        else:
            config.last_error = ""
            config.save(update_fields=["last_error", "updated_at"])
        return Response({"success": success, "detail": detail})
