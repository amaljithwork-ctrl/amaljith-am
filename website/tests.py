import json
import tempfile
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .emailing import send_contact_notification
from .models import ContactMessage, PortfolioProject, PortfolioSettings, Testimonial


@override_settings(ALLOWED_HOSTS=["testserver"])
class PortfolioBackendTests(TestCase):
    def test_confirmed_experience_is_rendered_from_database(self):
        response = self.client.get("/")
        self.assertContains(response, "Softzane Solutions")

    def test_published_projects_and_testimonials_are_database_driven(self):
        PortfolioProject.objects.create(
            title="Published project", slug="published-project", description="A real project summary.",
            image="projects/published-project.png", image_alt="Published project preview", is_published=True, featured=True,
        )
        Testimonial.objects.create(
            client_name="Client Example", quote="A confirmed and approved testimonial.", is_published=True,
        )
        self.assertContains(self.client.get("/"), "Published project")
        self.assertContains(self.client.get("/"), "A confirmed and approved testimonial.")
        self.assertContains(self.client.get("/projects/"), "Published project")

    def test_published_project_has_dynamic_case_study_page(self):
        PortfolioProject.objects.create(
            title="Case study project", slug="case-study-project", category="Web application",
            description="A concise project overview.", image="projects/case-study-project.png", role="Design and development",
            challenge="Bring a complex workflow into one clear interface.",
            approach="Mapped the user journey and built a responsive Django application.",
            outcome="A clear workflow for the target users.", is_published=True,
        )
        self.assertContains(self.client.get("/projects/"), 'href="/projects/case-study-project/"')
        response = self.client.get("/projects/case-study-project/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Case study project")
        self.assertContains(response, "Design and development")
        self.assertContains(response, "Bring a complex workflow into one clear interface.")
        self.assertContains(response, "A clear workflow for the target users.")

    def test_unpublished_project_case_study_returns_404(self):
        PortfolioProject.objects.create(title="Private draft", slug="private-draft", description="Not public.")
        self.assertEqual(self.client.get("/projects/private-draft/").status_code, 404)

    def test_unpublished_portfolio_content_is_not_public(self):
        PortfolioProject.objects.create(
            title="Draft project", slug="draft-project", description="Not public.", is_published=False,
        )
        Testimonial.objects.create(client_name="Draft client", quote="Not approved.", is_published=False)
        self.assertNotContains(self.client.get("/"), "Draft project")
        self.assertNotContains(self.client.get("/"), "Not approved.")

    def test_homepage_only_shows_featured_projects_but_portfolio_shows_all_published(self):
        PortfolioProject.objects.create(
            title="Featured work", slug="featured-work", description="Show this on Home.",
            image="projects/featured-work.png", is_published=True, featured=True,
        )
        PortfolioProject.objects.create(
            title="Other published work", slug="other-published-work", description="Show on Portfolio only.",
            image="projects/other-work.png", is_published=True, featured=False,
        )
        self.assertContains(self.client.get("/"), "Featured work")
        self.assertNotContains(self.client.get("/"), "Other published work")
        self.assertContains(self.client.get("/projects/"), "Featured work")
        self.assertContains(self.client.get("/projects/"), "Other published work")

    def test_homepage_portfolio_navigation_opens_portfolio_page(self):
        response = self.client.get("/")
        self.assertContains(response, 'href="/projects/"')
        self.assertNotContains(response, 'href="#selected-work"')

    def test_portfolio_category_filter_and_pagination(self):
        for index in range(7):
            PortfolioProject.objects.create(
                title=f"Django project {index}", slug=f"django-project-{index}", category="Django",
                description="Django case study.", image=f"projects/django-{index}.png", is_published=True,
            )
        PortfolioProject.objects.create(
            title="WordPress project", slug="wordpress-project", category="WordPress",
            description="WordPress case study.", image="projects/wordpress.png", is_published=True,
        )

        first_page = self.client.get("/projects/?category=Django")
        self.assertEqual(first_page.status_code, 200)
        self.assertContains(first_page, "Page 1 of 2")
        self.assertNotContains(first_page, "WordPress project")
        self.assertContains(first_page, 'href="?category=Django&amp;page=2"')

        second_page = self.client.get("/projects/?category=Django&page=2")
        self.assertEqual(second_page.status_code, 200)
        self.assertContains(second_page, "Page 2 of 2")
        self.assertContains(second_page, "Django project")
        self.assertNotContains(second_page, "WordPress project")

    def test_contact_form_saves_submission_when_resend_is_not_configured(self):
        response = self.client.post(
            "/contact/",
            {
                "full_name": "Amal Test",
                "email": "client@example.com",
                "phone": "+91 90000 00000",
                "service": "Python & Django development",
                "message": "I would like to discuss a Django site.",
                "company_website": "",
            },
        )
        self.assertRedirects(response, "/contact/")
        enquiry = ContactMessage.objects.get()
        self.assertEqual(enquiry.full_name, "Amal Test")
        self.assertEqual(enquiry.email_status, ContactMessage.EmailStatus.NOT_CONFIGURED)
        self.assertContains(self.client.get("/contact/"), "Full name")

    def test_invalid_contact_form_is_not_saved(self):
        response = self.client.post(
            "/contact/",
            {"full_name": "A", "email": "bad-email", "message": "", "company_website": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "Enter a valid email address.")

    def test_honeypot_drops_bot_submission(self):
        response = self.client.post(
            "/contact/",
            {
                "full_name": "Bot",
                "email": "bot@example.com",
                "message": "Spam",
                "company_website": "https://spam.example",
            },
        )
        self.assertRedirects(response, "/contact/")
        self.assertEqual(ContactMessage.objects.count(), 0)

    @override_settings(
        RESEND_API_KEY="re_test_key",
        RESEND_FROM_EMAIL="Portfolio <contact@example.com>",
        CONTACT_NOTIFICATION_EMAIL="amal@example.com",
    )
    @patch("website.emailing.urlopen")
    def test_resend_notification_uses_api_and_records_provider_id(self, mocked_urlopen):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b'{"id":"email_test_123"}'

        mocked_urlopen.return_value = FakeResponse()
        entry = ContactMessage.objects.create(
            full_name="Client Example",
            email="client@example.com",
            message="Please contact me.",
        )
        status, provider_id, error = send_contact_notification(entry)
        self.assertEqual(status, ContactMessage.EmailStatus.SENT)
        self.assertEqual(provider_id, "email_test_123")
        self.assertEqual(error, "")
        request = mocked_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(payload["to"], ["amal@example.com"])
        self.assertEqual(payload["reply_to"], "client@example.com")

    def test_resume_button_and_download_are_dynamic(self):
        homepage = self.client.get("/")
        self.assertContains(homepage, "My Resume")
        self.assertNotContains(homepage, 'href="/resume/download/"')
        with tempfile.TemporaryDirectory() as media_dir, override_settings(MEDIA_ROOT=media_dir):
            PortfolioSettings.objects.create(
                resume_file=SimpleUploadedFile("resume.pdf", b"%PDF-1.4 test content", content_type="application/pdf")
            )
            self.assertContains(self.client.get("/"), 'href="/resume/download/"')
            response = self.client.get("/resume/download/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["Content-Type"], "application/pdf")
            self.assertIn("attachment", response["Content-Disposition"])
            response.close()
