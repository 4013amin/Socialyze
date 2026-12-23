from django.shortcuts import render

# Create your views here.
from datetime import timedelta
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AIProviderConfig, AnalysisReport
from .serializers import (
    AnalyzeRequestSerializer,
    AnalysisReportSerializer,
    HistoryItemSerializer,
)
from .services.instagram_collector import CollectorError, get_instagram_page_data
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

        try:
            page = get_instagram_page_data(target, force_refresh=force_refresh)
        except CollectorError as err:
            return Response({"detail": str(err)}, status=status.HTTP_400_BAD_REQUEST)

        # اگر کاربر درخواست تحلیل تازه یا شبیه‌سازی نداده و گزارش خیلی جدید داریم، از کش برگردانیم
        active_config = AIProviderConfig.objects.filter(is_active=True).first()
        admin_forced_fallback = bool(active_config and active_config.force_fallback_mode)

        if not force_refresh and not simulate_fallback and not admin_forced_fallback:
            recent_report = page.reports.filter(
                created_at__gte=timezone.now() - timedelta(hours=1)
            ).filter(
                created_at__gte=page.last_fetched_at
            ).first()
            if recent_report:
                return Response(AnalysisReportSerializer(recent_report).data)

        # محاسبه آمار و نمودارها
        metrics = calculate_page_metrics(page)

        # تحلیل هوشمند با AI یا موتور جایگزین Fallback
        insights, engine_mode, model_used = analyze_with_ai_or_fallback(
            page=page,
            metrics=metrics,
            simulate_fallback=simulate_fallback,
        )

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
            })
        return Response({
            "configured": True,
            "provider_name": config.name,
            "model_name": config.model_name,
            "force_fallback_mode": config.force_fallback_mode,
            "total_requests": config.total_requests,
            "failed_requests": config.failed_requests,
        })