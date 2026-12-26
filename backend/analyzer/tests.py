import os
from unittest.mock import Mock, patch
from types import SimpleNamespace

from django.test import SimpleTestCase, TestCase
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from analyzer.models import InstagramPage
from analyzer.services.instagram_collector import (
	CollectorError,
	InstagramRateLimitError,
	_fetch_via_web_api,
	_fetch_via_embed,
	extract_username,
	get_instagram_page_data,
)
from analyzer.services.metrics_engine import _detect_niche, calculate_page_metrics
from analyzer.services.ai_analyzer import _create_chat_completion
from analyzer.views import AnalyzePageView


class InstagramCollectorTests(SimpleTestCase):
	def test_extracts_the_exact_username_from_instagram_profile_url(self):
		self.assertEqual(
			extract_username("https://www.instagram.com/amin.devy/"),
			"amin.devy",
		)

	@patch("analyzer.services.instagram_collector.InstagramPage.objects.update_or_create")
	@patch("analyzer.services.instagram_collector.InstagramPage.objects.filter")
	@patch("analyzer.services.instagram_collector._fetch_live_with_instaloader")
	@patch("analyzer.services.instagram_collector._fetch_via_web_api")
	def test_does_not_save_profile_data_for_a_different_username(
		self,
		fetch_via_web_api,
		fetch_live_with_instaloader,
		_filter_pages,
		update_or_create,
	):
		_filter_pages.return_value.first.return_value = None
		wrong_profile = {"username": "somebody_else"}
		fetch_via_web_api.return_value = wrong_profile
		fetch_live_with_instaloader.return_value = wrong_profile

		with self.assertRaisesRegex(CollectorError, "هویت پیج تأیید نشد"):
			get_instagram_page_data("requested_creator", force_refresh=True)

		update_or_create.assert_not_called()

	@patch("analyzer.services.instagram_collector.InstagramPage.objects.update_or_create")
	@patch("analyzer.services.instagram_collector.InstagramPage.objects.filter")
	@patch("analyzer.services.instagram_collector._fetch_live_with_instaloader")
	@patch("analyzer.services.instagram_collector._fetch_via_web_api")
	def test_refetches_legacy_cache_without_verified_identity(
		self,
		fetch_via_web_api,
		_fetch_live_with_instaloader,
		filter_pages,
		update_or_create,
	):
		legacy_page = SimpleNamespace(
			identity_verified=False,
			posts_snapshot=[{"caption": "possibly mismatched old data"}],
			last_fetched_at=timezone.now(),
			data_source="live",
		)
		filter_pages.return_value.first.return_value = legacy_page
		fetch_via_web_api.return_value = {
			"username": "requested_creator",
			"full_name": "Creator",
			"bio": "",
			"profile_pic_url": "",
			"followers_count": 100,
			"following_count": 10,
			"posts_count": 1,
			"is_verified": False,
			"posts": [],
			"data_source": "live",
		}
		update_or_create.return_value = (legacy_page, False)

		get_instagram_page_data("requested_creator")

		fetch_via_web_api.assert_called_once()
		update_or_create.assert_called_once()

	@patch("analyzer.services.instagram_collector.InstagramPage.objects.update_or_create")
	@patch("analyzer.services.instagram_collector.InstagramPage.objects.filter")
	@patch("analyzer.services.instagram_collector._fetch_live_with_instaloader")
	@patch("analyzer.services.instagram_collector._fetch_via_web_api")
	def test_uses_fresh_verified_live_cache_when_not_forced(
		self,
		fetch_via_web_api,
		fetch_live_with_instaloader,
		filter_pages,
		update_or_create,
	):
		cached_page = SimpleNamespace(
			username="requested_creator",
			identity_verified=True,
			data_source="live",
			posts_snapshot=[{"caption": "cached"}],
			last_fetched_at=timezone.now(),
		)
		filter_pages.return_value.first.return_value = cached_page

		result = get_instagram_page_data("requested_creator", force_refresh=False)

		self.assertIs(result, cached_page)
		fetch_via_web_api.assert_not_called()
		fetch_live_with_instaloader.assert_not_called()
		update_or_create.assert_not_called()

	@patch("analyzer.services.instagram_collector.InstagramPage.objects.update_or_create")
	@patch("analyzer.services.instagram_collector.InstagramPage.objects.filter")
	@patch("analyzer.services.instagram_collector._fetch_live_with_instaloader")
	@patch("analyzer.services.instagram_collector._fetch_via_web_api")
	def test_uses_sample_snapshot_immediately_when_live_is_rate_limited(
		self,
		fetch_via_web_api,
		fetch_live_with_instaloader,
		filter_pages,
		update_or_create,
	):
		filter_pages.return_value.first.return_value = None
		fetch_via_web_api.side_effect = InstagramRateLimitError("429")
		update_or_create.return_value = (SimpleNamespace(username="zoomit"), True)

		get_instagram_page_data("zoomit", force_refresh=True)

		fetch_live_with_instaloader.assert_not_called()
		defaults = update_or_create.call_args.kwargs["defaults"]
		self.assertEqual(defaults["data_source"], "demo_snapshot")
		self.assertTrue(defaults["posts_snapshot"])

	@patch("analyzer.services.instagram_collector.httpx2.Client")
	def test_web_api_sends_csrf_header_and_proxy(self, mock_client_cls):
		response = Mock(status_code=200)
		response.json.return_value = {
			"data": {
				"user": {
					"username": "creator",
					"edge_owner_to_timeline_media": {},
				}
			}
		}
		client = mock_client_cls.return_value.__enter__.return_value
		client.get.return_value = response

		with patch.dict(
			os.environ,
			{
				"INSTAGRAM_SESSIONID": "session",
				"INSTAGRAM_CSRFTOKEN": "csrf-token",
				"INSTAGRAM_PROXY": "http://proxy:8080",
			},
			clear=False,
		):
			_fetch_via_web_api("creator")

		self.assertEqual(mock_client_cls.call_args.kwargs["proxy"], "http://proxy:8080")
		self.assertTrue(mock_client_cls.call_args.kwargs["http2"])
		kwargs = client.get.call_args.kwargs
		self.assertEqual(kwargs["headers"]["X-CSRFToken"], "csrf-token")

	@patch("analyzer.services.instagram_collector.httpx2.Client")
	def test_embed_fetch_parses_profile_and_recent_posts(self, mock_client_cls):
		import json

		context = {
			"username": "creator",
			"full_name": "Creator Name",
			"is_verified": True,
			"followers_count": 1200,
			"posts_count": 25,
			"graphql_media": [
				{
					"shortcode_media": {
						"__typename": "GraphVideo",
						"shortcode": "abc123",
						"is_video": True,
						"edge_liked_by": {"count": 42},
						"edge_media_to_comment": {"count": 5},
						"edge_media_to_caption": {"edges": [{"node": {"text": "تست #هوش_مصنوعی"}}]},
						"taken_at_timestamp": 1735000000,
					}
				}
			],
		}
		response = Mock(status_code=200)
		response.text = '"contextJSON":' + json.dumps(json.dumps({"context": context}))
		client = mock_client_cls.return_value.__enter__.return_value
		client.get.return_value = response

		data = _fetch_via_embed("creator")

		self.assertEqual(data["username"], "creator")
		self.assertEqual(data["followers_count"], 1200)
		self.assertTrue(data["is_verified"])
		self.assertEqual(len(data["posts"]), 1)
		self.assertEqual(data["posts"][0]["type"], "reel")
		self.assertEqual(data["posts"][0]["likes"], 42)
		self.assertEqual(data["posts"][0]["hashtags"], ["هوش_مصنوعی"])


class NicheDetectionTests(SimpleTestCase):
	def test_detects_niche_from_profile_bio(self):
		self.assertEqual(
			_detect_niche("مربی بدنسازی و تمرین در خانه", []),
			"ورزش و تناسب اندام",
		)

	def test_bio_signal_outweighs_a_single_unrelated_caption_keyword(self):
		self.assertEqual(
			_detect_niche("مزون لباس و استایل روز", ["آموزش کوتاه امروز"]),
			"مد و پوشاک",
		)


class OpenRouterRequestTests(SimpleTestCase):
	def test_disables_reasoning_for_openrouter_free_router(self):
		client = Mock()
		config = SimpleNamespace(
			base_url="https://openrouter.ai/api/v1",
			model_name="openrouter/free",
			temperature=0.7,
			max_tokens=1500,
		)

		_create_chat_completion(client, config, [{"role": "user", "content": "test"}])

		self.assertEqual(
			client.chat.completions.create.call_args.kwargs["extra_body"],
			{"reasoning": {"effort": "none"}},
		)

	def test_does_not_send_openrouter_reasoning_options_to_other_models(self):
		client = Mock()
		config = SimpleNamespace(
			base_url="https://openrouter.ai/api/v1",
			model_name="meta-llama/llama-3.3-70b-instruct:free",
			temperature=0.7,
			max_tokens=1500,
		)

		_create_chat_completion(client, config, [{"role": "user", "content": "test"}])

		self.assertNotIn("extra_body", client.chat.completions.create.call_args.kwargs)


class UnavailableProfileReportTests(TestCase):
	@patch("analyzer.views.analyze_with_ai_or_fallback")
	@patch("analyzer.views.get_instagram_page_data")
	def test_report_keeps_rate_limit_reason_when_ai_succeeds(
		self,
		get_instagram_page_data,
		analyze_with_ai,
	):
		get_instagram_page_data.side_effect = CollectorError(
			"Instagram API وب: درخواست به علت محدودیت موقت (429) رد شد."
		)
		analyze_with_ai.return_value = (
			{
				"tone_summary": "اطلاعات زنده در دسترس نیست.",
				"strengths": [],
				"weaknesses": [],
				"content_ideas": [],
			},
			"ai",
			"test-model",
		)
		request = APIRequestFactory().post(
			"/api/analyze/",
			{"target": "amin.devv"},
			format="json",
		)

		response = AnalyzePageView.as_view()(request)

		self.assertEqual(response.status_code, 201)
		self.assertFalse(response.data["metrics_data"]["data_available"])
		self.assertIn("429", response.data["insights_data"]["data_warning"])
		self.assertEqual(response.data["page"]["followers_count"], 0)

	@patch("analyzer.views.analyze_with_ai_or_fallback")
	@patch("analyzer.views.get_instagram_page_data")
	def test_collector_error_preserves_existing_page(
		self,
		get_instagram_page_data,
		analyze_with_ai,
	):
		existing_page = InstagramPage.objects.create(
			username="amin.devv",
			full_name="Amin",
			followers_count=1234,
			posts_snapshot=[{"caption": "old healthy post"}],
			data_source="live",
			identity_verified=True,
		)
		get_instagram_page_data.side_effect = CollectorError("429 rate limited")
		analyze_with_ai.return_value = (
			{
				"tone_summary": "اطلاعات زنده در دسترس نیست.",
				"strengths": [],
				"weaknesses": [],
				"content_ideas": [],
			},
			"ai",
			"test-model",
		)
		request = APIRequestFactory().post(
			"/api/analyze/",
			{"target": "amin.devv"},
			format="json",
		)

		response = AnalyzePageView.as_view()(request)

		existing_page.refresh_from_db()
		self.assertEqual(response.status_code, 201)
		self.assertFalse(response.data["metrics_data"]["data_available"])
		self.assertEqual(response.data["page"]["followers_count"], 0)
		self.assertEqual(existing_page.full_name, "Amin")
		self.assertEqual(existing_page.followers_count, 1234)
		self.assertEqual(existing_page.posts_snapshot, [{"caption": "old healthy post"}])
		self.assertEqual(existing_page.data_source, "live")
		self.assertTrue(existing_page.identity_verified)
		self.assertEqual(
			InstagramPage.objects.filter(username="amin.devv").count(),
			1,
		)
