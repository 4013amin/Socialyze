import json
import os
import re
from openai import OpenAI

from analyzer.models import AIProviderConfig, InstagramPage
from .fallback_engine import run_fallback_analysis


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
        "profile_name": page.full_name,
        "bio": page.bio,
        "followers": page.followers_count,
        "following": page.following_count,
        "total_posts": page.posts_count,
        "is_verified": page.is_verified,
        "sampled_posts_count": len(sample_captions),
        "detected_niche": metrics.get("detected_niche"),
        "health_score": metrics.get("health_score"),
        "engagement_rate_percent": metrics.get("engagement_rate"),
        "posts_per_week": metrics.get("posts_per_week"),
        "format_distribution": metrics.get("charts", {}).get("format_distribution", []),
        "content_stats": metrics.get("content_stats", {}),
        "best_posting_time": metrics.get("best_posting_time"),
        "recent_posts_sample": sample_captions,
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
- Provide exactly 3 creative, actionable content_ideas tailored specifically to this page's niche and bio.
- Base every observation on the supplied profile and post data; do not invent audience traits, causes, or performance trends.
- Treat recent_posts_sample as a limited sample, not the complete account history. Mention uncertainty when the sample is too small.
- Use the actual caption language and recurring topics when proposing ideas and hashtags; do not use generic hashtags unrelated to the page.
- Distinguish observed metrics from recommendations, and do not claim that a tactic guarantees growth.
- "format" must be one of: "ریلز", "اسلایدی", "تک‌عکس".
- Output ONLY raw JSON without any markdown or extra explanation.
"""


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

    api_key = (config.api_key or os.getenv("OPENROUTER_API_KEY", "")).strip()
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
        response = client.chat.completions.create(
            model=config.model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert Instagram marketing strategist. Always respond strictly in valid JSON format with Persian (Farsi) text.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        raw_content = response.choices[0].message.content
        insights = _extract_json_from_text(raw_content)
        insights["best_posting_time"] = metrics.get("best_posting_time", "۱۸ تا ۲۱")
        insights["fallback_reason"] = ""

        used_model = getattr(response, "model", None) or config.model_name
        return insights, "ai", used_model

    except Exception as exc:
        # ثبت خطا در پنل ادمین و سوئیچ خودکار به موتور Fallback
        error_msg = str(exc)[:500]
        config.failed_requests += 1
        config.last_error = error_msg
        config.save(update_fields=["failed_requests", "last_error"])

        insights = run_fallback_analysis(
            page,
            metrics,
            reason=f"خطا یا اتمام سهمیه سرویس AI ({config.name}) - سوئیچ خودکار به موتور داخلی",
        )
        return insights, "fallback", "internal-rule-engine"