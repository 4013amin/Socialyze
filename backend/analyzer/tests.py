from unittest.mock import Mock, patch
from types import SimpleNamespace

from django.test import SimpleTestCase
from django.utils import timezone

from analyzer.services.instagram_collector import (
	CollectorError,
	extract_username,
	get_instagram_page_data,
)
from analyzer.services.metrics_engine import _detect_niche, calculate_page_metrics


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
