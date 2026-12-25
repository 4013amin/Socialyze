import json
import os
import re
from openai import OpenAI

from analyzer.models import AIProviderConfig, InstagramPage
from .fallback_engine import run_fallback_analysis


def _safe_ai_failure_reason(exc: Exception) -> str:
    """Explain common provider failures without exposing API keys or raw responses."""
    status_code = getattr(exc, "status_code", None)
    if status_code in (401, 403):
        return (
            f"سرویس ارائه‌دهنده کلید انتخاب‌شده را با پاسخ {status_code} رد کرد. "
            "کلید و نشانی API را برای همین اتصال بررسی کنید."
        )
    if status_code == 429:
        return "سهمیه یا محدودیت درخواست سرویس هوش مصنوعی به پایان رسیده است؛ بعداً دوباره تلاش کنید."
    if status_code == 404:
        return "مدل یا نشانی سرویس هوش مصنوعی پیدا نشد؛ تنظیمات مدل را بررسی کنید."
    if "timeout" in type(exc).__name__.lower():
        return "پاسخ سرویس هوش مصنوعی دیر رسید؛ کمی بعد دوباره تلاش کنید."
    if "connection" in type(exc).__name__.lower() or "proxy" in type(exc).__name__.lower():
        return "ارتباط HTTPS با سرویس مدل برقرار نشد؛ پراکسی یا اتصال شبکهٔ بک‌اند را بررسی کنید."
    if isinstance(exc, UnicodeError):
        return "کلید ذخیره‌شده قالب معتبری ندارد؛ کلید API را دوباره به‌صورت متن ساده وارد کنید."
    if isinstance(exc, ValueError):
        return "مدل پاسخ خالی یا JSON نامعتبر برگرداند؛ مدل و سقف توکن خروجی را بررسی کنید."
    return "سرویس هوش مصنوعی پاسخ قابل استفاده‌ای نداد؛ تنظیمات سرویس را بررسی کنید."


def _extract_json_from_text(raw_text: str) -> dict:
    """استخراج ایمن JSON حتی اگر مدل دور آن ```json قرار داده باشد یا متن اضافی داشته باشد"""
    cleaned = (raw_text or "").strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    decoder = json.JSONDecoder()
    start = cleaned.find("{")
    if start == -1:
        raise ValueError("خروجی هوش مصنوعی شامل ساختار JSON معتبر نبود.")

    try:
        data, _ = decoder.raw_decode(cleaned[start:])
    except json.JSONDecodeError:
        # Falcons آخری: تلاش برای یافتن یک بلوک {...} متوازن
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError("خروجی هوش مصنوعی شامل ساختار JSON معتبر نبود.")
        data = json.loads(match.group(0))

    if not isinstance(data, dict):
        raise ValueError("خروجی هوش مصنوعی یک شیء JSON (Object) نیست.")

    required_keys = ["tone_summary", "strengths", "weaknesses", "content_ideas"]
    for key in required_keys:
        if key not in data:
            raise ValueError(f"کلید ضروری {key} در پاسخ هوش مصنوعی وجود ندارد.")
    return data


def _build_prompt(page: InstagramPage, metrics: dict) -> str:
    data_available = metrics.get("data_available", page.data_source != "unavailable")
    recommendation_context = metrics.get("recommendation_context") or {}
    posts = page.posts_snapshot or []
    sample_captions = [
        {
            "format": p.get("type", "نامشخص"),
            "likes": p.get("likes", 0),
            "comments": p.get("comments", 0),
            "timestamp": p.get("timestamp", ""),
            "hashtags": p.get("hashtags", []),
            "caption": (p.get("caption") or "")[:400],
        }
        for p in posts[:10]
    ]

    summary_payload = {
        "username": page.username,
        "data_available": data_available,
        "data_note": (
            "Current Instagram data could not be fetched. Account performance, audience, and current activity are unknown. "
            "If historical_recommendation_context is present, use it only to tailor content ideas and explicitly treat it as old."
            if not data_available else "Profile and recent post data were fetched."
        ),
        "profile_name": page.full_name if data_available else None,
        "bio": page.bio if data_available else None,
        "followers": page.followers_count if data_available else None,
        "following": page.following_count if data_available else None,
        "total_posts": page.posts_count if data_available else None,
        "is_verified": page.is_verified if data_available else None,
        "sampled_posts_count": len(sample_captions) if data_available else 0,
        "detected_niche": metrics.get("detected_niche") if data_available else None,
        "health_score": metrics.get("health_score") if data_available else None,
        "engagement_rate_percent": metrics.get("engagement_rate") if data_available else None,
        "posts_per_week": metrics.get("posts_per_week") if data_available else None,
        "format_distribution": metrics.get("charts", {}).get("format_distribution", []) if data_available else [],
        "content_stats": metrics.get("content_stats", {}) if data_available else None,
        "best_posting_time": metrics.get("best_posting_time") if data_available else None,
        "recent_posts_sample": sample_captions if data_available else [],
        "historical_recommendation_context": (
            {
                "age_days": recommendation_context.get("age_days"),
                "bio": recommendation_context.get("bio", ""),
                "captions": recommendation_context.get("captions", []),
            }
            if not data_available and recommendation_context else None
        ),
    }

    return f"""
Analyze this Instagram page data and respond ONLY with a valid JSON object in Persian (Farsi).

Input Data:
{json.dumps(summary_payload, ensure_ascii=False)}

Required JSON Schema (strictly follow these exact keys):
{{
  "tone_summary": "یک پاراگراف کوتاه درباره وضعیت کلی و لحن پیج به فارسی",
  "strengths": ["نقطه قوت ۱", "نقطه قوت ۲", "نقطه قوت ۳"],
  "weaknesses": ["نقطه قابل بهبود ۱", "نقطه قابل بهبود ۲", "نقطه قابل بهبود ۳"],
  "content_ideas": [
    {{
      "format": "ریلز",
      "title": "عنوان ایده محتوا",
      "hook": "جمله قلاب ۳ ثانیه اول ویدیو یا اسلاید اول",
      "description": "توضیح کوتاه نحوه اجرا در ۱ تا ۲ جمله",
      "hashtags": ["#هشتگ۱", "#هشتگ۲", "#هشتگ۳"]
    }}
  ]
}}

Rules:
- Provide exactly 3 creative, actionable content_ideas tailored to the supplied information; if no niche or bio is available, make the ideas broadly useful.
- Base every observation on the supplied profile and post data; do not invent audience traits, causes, or performance trends.
- Treat recent_posts_sample as a limited sample, not the complete account history. Mention uncertainty when the sample is too small.
- Use the actual caption language and recurring topics when proposing ideas and hashtags; do not use generic hashtags unrelated to the page.
- Distinguish observed metrics from recommendations, and do not claim that a tactic guarantees growth.
- If data_available is false, state that current account performance cannot be assessed and do not invent strengths, weaknesses, or audience traits. If historical_recommendation_context exists, you may use its old bio/captions only to tailor content ideas; describe the topic as an inference from old content, never as a verified current niche. Otherwise use broadly useful ideas and say the niche is unknown.
- Do not make guaranteed-growth claims or present posting frequency, formats, hashtags, or times as universal rules. Frame them as ideas to test unless the supplied metrics directly support a comparison.
- "format" must be one of: "ریلز", "اسلایدی", "تک‌عکس".
- Output ONLY raw JSON without any markdown or extra explanation.
"""


def _get_config_api_key(config: AIProviderConfig) -> tuple[str, str | None]:
    """Use the saved connection key before a matching environment fallback."""
    database_key = (config.api_key or "").strip()
    if "•" in database_key or database_key.lower() in {"configured", "your-openrouter-api-key-here"}:
        database_key = ""
    if database_key:
        return database_key, "settings"

    base_url = (config.base_url or "").lower()
    if "api.openai.com" in base_url:
        env_names = ("OPENAI_API_KEY",)
    elif "openrouter.ai" in base_url:
        env_names = ("OPENROUTER_API_KEY",)
    else:
        env_names = ()
    for env_name in env_names:
        value = os.getenv(env_name, "").strip()
        if value:
            return value, "environment"
    return "", None


def _create_chat_completion(client, config: AIProviderConfig, messages: list):
    kwargs = {"model": config.model_name, "messages": messages}
    if config.model_name.lower().startswith("gpt-6"):
        kwargs.update({
            "max_completion_tokens": config.max_tokens,
            "reasoning_effort": "none",
        })
    else:
        kwargs.update({"temperature": config.temperature, "max_tokens": config.max_tokens})
        if (
            "openrouter.ai" in (config.base_url or "").lower()
            and config.model_name.lower() in {"openrouter/free", "openrouter/auto"}
        ):
            kwargs["extra_body"] = {"reasoning": {"effort": "none"}}
    return client.chat.completions.create(**kwargs)


def test_ai_provider_connection(config: AIProviderConfig) -> tuple[bool, str]:
    """Perform a short test request for a saved provider configuration."""
    api_key, _ = _get_config_api_key(config)
    if not api_key:
        return False, "برای این اتصال کلید API تنظیم نشده است."
    try:
        client = OpenAI(
            base_url=config.base_url,
            api_key=api_key,
            timeout=min(config.timeout_seconds, 20),
            default_headers={"HTTP-Referer": "http://localhost:5173", "X-Title": "Socialyze"},
        )
        response = _create_chat_completion(
            client, config, [{"role": "user", "content": "Reply with exactly OK."}]
        )
        if not response.choices or not (response.choices[0].message.content or "").strip():
            return False, "سرویس پاسخ خالی برگرداند."
        return True, f"اتصال موفق بود؛ مدل پاسخ‌دهنده: {getattr(response, 'model', None) or config.model_name}"
    except Exception as exc:
        return False, _safe_ai_failure_reason(exc)


def analyze_with_ai_or_fallback(
    page: InstagramPage,
    metrics: dict,
    simulate_fallback: bool = False,
) -> tuple[dict, str, str]:
    """
    خروجی: (insights_dict, engine_mode, model_used)
    engine_mode برابر "ai" یا "fallback" خواهد بود.
    """
    if simulate_fallback:
        insights = run_fallback_analysis(page, metrics, reason="شبیه‌سازی اتمام توکن توسط کاربر")
        return insights, "fallback", "internal-rule-engine"

    config = AIProviderConfig.objects.filter(is_active=True).first()
    if not config:
        insights = run_fallback_analysis(page, metrics, reason="هیچ سرویس هوش مصنوعی فعالی در پنل ادمین ثبت نشده است")
        return insights, "fallback", "internal-rule-engine"

    if config.force_fallback_mode:
        insights = run_fallback_analysis(page, metrics, reason="حالت پشتیبان اجباری از پنل ادمین فعال شده است")
        return insights, "fallback", "internal-rule-engine"

    api_key, key_source = _get_config_api_key(config)
    if not api_key:
        insights = run_fallback_analysis(page, metrics, reason="کلید API برای سرویس فعال تنظیم نشده است")
        return insights, "fallback", "internal-rule-engine"

    try:
        config.total_requests += 1
        config.save(update_fields=["total_requests"])

        client = OpenAI(
            base_url=config.base_url,
            api_key=api_key,
            timeout=config.timeout_seconds,
            default_headers={
                "HTTP-Referer": "http://localhost:5173",
                "X-Title": "InstaAnalyze University Project",
            },
        )

        prompt = _build_prompt(page, metrics)
        response = _create_chat_completion(
            client,
            config,
            [
                {
                    "role": "system",
                    "content": "You are an expert Instagram marketing strategist. Always respond strictly in valid JSON format with Persian (Farsi) text.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        if not response.choices:
            raise ValueError("پاسخ مدل هیچ گزینه‌ای نداشت.")
        choice = response.choices[0]
        raw_content = choice.message.content
        if not raw_content and choice.finish_reason == "length":
            raise ValueError("پاسخ مدل پیش از تولید متن به سقف توکن رسید.")
        insights = _extract_json_from_text(raw_content)
        insights["best_posting_time"] = (
            metrics.get("best_posting_time", "۱۸ تا ۲۱")
            if metrics.get("data_available", page.data_source != "unavailable")
            else "از داده‌های موجود قابل تعیین نیست"
        )
        if not metrics.get("data_available", page.data_source != "unavailable"):
            if metrics.get("recommendation_context"):
                insights["tone_summary"] = (
                    "آمار زندهٔ پیج در دسترس نیست و عملکرد فعلی آن قابل ارزیابی نیست. "
                    "ایده‌ها از بیو یا کپشن‌های ذخیره‌شدهٔ قبلی الهام گرفته‌اند و لزوماً وضعیت امروز پیج را نشان نمی‌دهند."
                )
            else:
                insights["tone_summary"] = (
                    "به اطلاعات قابل اتکای پیج دسترسی نداشتیم؛ بنابراین عملکرد، لحن و حوزهٔ فعالیت آن قابل ارزیابی نیست. "
                    "ایده‌های زیر عمومی‌اند و با دریافت بیو یا پست‌ها می‌توان آن‌ها را اختصاصی‌تر کرد."
                )
            insights["strengths"] = []
            insights["weaknesses"] = ["برای ارزیابی اختصاصی، بیو و چند پست اخیر پیج لازم است."]
        insights["fallback_reason"] = ""

        if config.last_error:
            config.last_error = ""
            config.save(update_fields=["last_error"])

        used_model = getattr(response, "model", None) or config.model_name
        return insights, "ai", used_model

    except Exception as exc:
        # ثبت خطا در پنل ادمین و سوئیچ خودکار به موتور Fallback
        # Provider exceptions can include request headers or credential fragments.
        # Keep only the sanitized diagnosis in persistent admin-visible state.
        error_msg = _safe_ai_failure_reason(exc)
        config.failed_requests += 1
        config.last_error = error_msg
        config.save(update_fields=["failed_requests", "last_error"])

        insights = run_fallback_analysis(
            page,
            metrics,
            reason=(
                f"تحلیل با هوش مصنوعی انجام نشد (منبع کلید: "
                f"{'تنظیمات اتصال' if key_source == 'settings' else 'متغیر محیطی'}). "
                f"{_safe_ai_failure_reason(exc)}"
            ),
        )
        return insights, "fallback", "internal-rule-engine"
