import re

from django.shortcuts import render

# Create your views here.
from datetime import timedelta
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AIProviderConfig, AnalysisReport, InstagramPage
from .serializers import (
    AnalyzeRequestSerializer,
    AnalysisReportSerializer,
    HistoryItemSerializer,
)
from .services.instagram_collector import CollectorError, extract_username, get_instagram_page_data
from .services.metrics_engine import calculate_page_metrics
from .services.ai_analyzer import analyze_with_ai_or_fallback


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
            page = get_instagram_page_data(target, force_refresh=force_refresh)
            analysis_page = page
        except CollectorError as err:
            data_error = str(err)
            username = extract_username(target)
            page = InstagramPage.objects.filter(username=username).first()
            if page is None:
                page = InstagramPage.objects.create(
                    username=username,
                    data_source="unavailable",
                    identity_verified=False,
                )

            # Keep any previously fetched profile intact in the database. This unsaved,
            # empty view is used for this report so stale counts/posts are never analyzed.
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

        # اگر کاربر درخواست تحلیل تازه یا شبیه‌سازی نداده و گزارش خیلی جدید داریم، از کش برگردانیم
        active_config = AIProviderConfig.objects.filter(is_active=True).first()
        admin_forced_fallback = bool(active_config and active_config.force_fallback_mode)

        if not force_refresh and not simulate_fallback and not admin_forced_fallback:
            recent_report = page.reports.filter(
                created_at__gte=timezone.now() - timedelta(hours=1)
            ).filter(
                created_at__gte=page.last_fetched_at
            ).first()
            if recent_report and recent_report.metrics_data.get("data_available", True):
                return Response(AnalysisReportSerializer(recent_report).data)

        # محاسبه آمار و نمودارها
        metrics = calculate_page_metrics(analysis_page)
        metrics["data_available"] = not bool(data_error)

        # تحلیل هوشمند با AI یا موتور جایگزین Fallback
        insights, engine_mode, model_used = analyze_with_ai_or_fallback(
            page=analysis_page,
            metrics=metrics,
            simulate_fallback=simulate_fallback,
        )
        if data_error:
            insights["data_warning"] = (
                "اطلاعات اینستاگرام دریافت نشد؛ آمار پیج محاسبه نشده و پیشنهادها بر پایهٔ اطلاعات محدود هستند."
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
            metrics_data=metrics,
            insights_data=insights,
        )
        if data_error:
            report.page = analysis_page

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
        error_code = re.search(r"(?:Error code:\s*|status(?:_code)?[=: ]+)(\d{3})", config.last_error or "", re.I)
        return Response({
            "configured": True,
            "provider_name": config.name,
            "model_name": config.model_name,
            "force_fallback_mode": config.force_fallback_mode,
            "total_requests": config.total_requests,
            "failed_requests": config.failed_requests,
            "last_error_status_code": int(error_code.group(1)) if error_code else None,
        })
