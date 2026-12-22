import json
import uuid

from bs4 import BeautifulSoup
from django.conf import settings
from django.test import TestCase

from apps.core.factories import ContentPageFactory, HomePageFactory
from apps.core.models.feedback import Feedback


class TestFeedback(TestCase):
    def setUp(self):
        self.home = HomePageFactory()
        self.target_page = ContentPageFactory(parent=self.home)

    def test_happy_feedback(self):
        payload = {
            "feedback": "happy",
        }
        res = self.client.post(
            self.target_page.url,
            json.dumps(payload),
            content_type="application/json; charset=UTF-8",
        )
        data = res.json()
        self.assertEqual(set(data), {"token"})
        feedback_obj = Feedback.objects.get(token=data["token"])
        self.assertEqual(feedback_obj.feedback, "happy")
        self.assertEqual(feedback_obj.feedback_text, "")
        self.assertEqual(feedback_obj.page.specific, self.target_page)

    def test_unhappy_feedback(self):
        payload = {
            "feedback": "unhappy",
        }
        res = self.client.post(
            self.target_page.url,
            json.dumps(payload),
            content_type="application/json; charset=UTF-8",
        )
        data = json.loads(res.content)
        feedback_obj = Feedback.objects.get(token=data["token"])
        self.assertEqual(feedback_obj.feedback, "unhappy")
        self.assertEqual(feedback_obj.feedback_text, "")
        self.assertEqual(feedback_obj.page.specific, self.target_page)

    def test_update_feedback_unhappy(self):
        payload1 = {
            "feedback": "unhappy",
        }
        res1 = self.client.post(
            self.target_page.url,
            json.dumps(payload1),
            content_type="application/json; charset=UTF-8",
        )
        data1 = json.loads(res1.content)
        payload2 = {
            "token": data1["token"],
            "feedback_text": "some unhappy feedback text",
        }
        res2 = self.client.post(
            self.target_page.url,
            json.dumps(payload2),
            content_type="application/json; charset=UTF-8",
        )
        data2 = json.loads(res2.content)
        self.assertEqual(data1["token"], data2["token"])
        feedback_obj = Feedback.objects.get(token=data1["token"])
        self.assertEqual(feedback_obj.feedback_text, "some unhappy feedback text")
        self.assertEqual(feedback_obj.feedback, "unhappy")
        self.assertEqual(feedback_obj.page.specific, self.target_page)

    def test_update_feedback_happy(self):
        payload1 = {
            "feedback": "happy",
        }
        res1 = self.client.post(
            self.target_page.url,
            json.dumps(payload1),
            content_type="application/json; charset=UTF-8",
        )
        data1 = json.loads(res1.content)
        payload2 = {
            "token": data1["token"],
            "feedback_text": "some happy feedback text",
        }
        res2 = self.client.post(
            self.target_page.url,
            json.dumps(payload2),
            content_type="application/json; charset=UTF-8",
        )
        data2 = json.loads(res2.content)
        self.assertEqual(data1["token"], data2["token"])
        feedback_obj = Feedback.objects.get(token=data1["token"])
        self.assertEqual(feedback_obj.feedback_text, "some happy feedback text")
        self.assertEqual(feedback_obj.feedback, "happy")
        self.assertEqual(feedback_obj.page.specific, self.target_page)

    def test_status_region_rendered_before_feedback(self):
        # The confirmation message is announced through this live region, so it
        # needs to be on the page before the feedback buttons are used.
        res = self.client.get(self.target_page.url)
        self.assertContains(
            res,
            '<div class="feedback__status" role="status" tabindex="-1" dir="auto" '
            'data-feedback-status data-feedback-confirmation="Thanks for your feedback!"></div>',
            html=True,
        )

    def test_feedback_buttons_use_native_popovers(self):
        response = self.client.get(self.target_page.url)
        soup = BeautifulSoup(response.content, "html.parser")

        cases = [
            ("happy", "Happy", "This page was helpful"),
            ("unhappy", "Unhappy", "This page could be improved"),
        ]
        for feedback, label, description in cases:
            with self.subTest(feedback=feedback):
                button = soup.select_one(f"[data-{feedback}-button]")
                popover_id = f"feedback-{feedback}-tooltip"
                self.assertEqual(button["aria-label"], label)
                self.assertEqual(button["aria-describedby"], popover_id)
                self.assertEqual(button["popovertarget"], popover_id)
                self.assertEqual(button["popovertargetaction"], "show")
                self.assertIn("data-feedback-tooltip-target", button.attrs)
                self.assertNotIn("data-bs-toggle", button.attrs)

                popover = soup.find(id=popover_id)
                self.assertEqual(popover["popover"], "auto")
                self.assertEqual(popover["role"], "tooltip")
                self.assertEqual(popover.get_text(strip=True), description)

    def test_csrf_token_exists(self):
        cookie = self.client.cookies.get(settings.CSRF_COOKIE_NAME)
        self.assertIsNone(cookie)

        # After opening a page, a cookie containing the CSRF token must be set,
        # as it is used in the JS when submitting feedback.
        self.client.get(self.target_page.url)
        cookie = self.client.cookies.get(settings.CSRF_COOKIE_NAME)
        self.assertIsNotNone(cookie)

    def test_update_feedback_invalid_token_is_rejected(self):
        """A guessed/invalid token must not mutate any existing feedback."""
        res1 = self.client.post(
            self.target_page.url,
            json.dumps({"feedback": "unhappy"}),
            content_type="application/json; charset=UTF-8",
        )
        data1 = json.loads(res1.content)
        original = Feedback.objects.get(token=data1["token"])

        for token in (str(uuid.uuid4()), "not-a-uuid", None, original.pk):
            with self.subTest(token=token):
                response = self.client.post(
                    self.target_page.url,
                    {"token": token, "feedback_text": "Comment"},
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, 404)

        original.refresh_from_db()
        self.assertEqual(original.feedback_text, "")
        self.assertEqual(Feedback.objects.count(), 1)

    def test_legacy_feedback_update_is_rejected(self):
        feedback = Feedback.objects.create(page=self.target_page, feedback="happy")

        response = self.client.post(
            self.target_page.url,
            {"pk": feedback.pk, "feedback_text": "Comment"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Feedback.objects.count(), 1)
        feedback.refresh_from_db()
        self.assertEqual(feedback.feedback_text, "")

    def test_update_feedback_token_scoped_to_page(self):
        """A valid token from another page must not allow updating here."""
        other_page = ContentPageFactory(parent=self.home)
        res1 = self.client.post(
            self.target_page.url,
            json.dumps({"feedback": "unhappy"}),
            content_type="application/json; charset=UTF-8",
        )
        data1 = json.loads(res1.content)
        original = Feedback.objects.get(token=data1["token"])

        # Use the valid token, but POST to a different page's URL.
        res2 = self.client.post(
            other_page.url,
            json.dumps({"token": data1["token"], "feedback_text": "cross-page text"}),
            content_type="application/json; charset=UTF-8",
        )
        self.assertEqual(res2.status_code, 404)

        original.refresh_from_db()
        self.assertEqual(original.feedback_text, "")
        self.assertEqual(original.page.specific, self.target_page)
