from django.urls import path
from .views import AnalyzePageView, ReportHistoryView, ReportDetailView, AIStatusView

urlpatterns = [
    path("analyze/", AnalyzePageView.as_view(), name="analyze-page"),
    path("history/", ReportHistoryView.as_view(), name="report-history"),
    path("reports/<int:pk>/", ReportDetailView.as_view(), name="report-detail"),
    path("status/", AIStatusView.as_view(), name="ai-status"),
]