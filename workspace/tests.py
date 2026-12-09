import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Applicant, Job
from .nlp import evidence


User = get_user_model()


@override_settings(OLLAMA_MODEL="")
class WorkspaceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = User.objects.create_user(username="owner", password="SafePass-417!")
        cls.other = User.objects.create_user(username="other", password="SafePass-418!")
        cls.job = Job.objects.create(owner=cls.recruiter, title="Backend Developer", team="Engineering",
                                     description="Build and test Django routes.", required_skills="Django, pytest")
        cls.applicant = Applicant.objects.create(job=cls.job, name="Demo Person",
                                                  resume="Built and tested Django APIs with pytest.")

    def setUp(self):
        self.client.force_login(self.recruiter)

    def test_login_and_registration_are_dedicated_and_signup_is_isolated(self):
        self.client.logout()
        self.assertRedirects(self.client.get(reverse("dashboard")), "/accounts/login/?next=/")
        self.assertContains(self.client.get(reverse("login")), "Welcome back")
        self.assertContains(self.client.get(reverse("register")), "Create your workspace")
        response = self.client.post(reverse("register"), {"username": "fresh",
                                                           "password1": "Private-Picnic-9248!",
                                                           "password2": "Private-Picnic-9248!"}, follow=True)
        self.assertContains(response, "Your private workspace is ready")
        self.assertNotContains(response, "Backend Developer")
        self.assertFalse(User.objects.get(username="fresh").is_staff)
        self.assertEqual(self.client.get(reverse("applicant_detail", args=[self.applicant.pk])).status_code, 404)

    def test_dashboard_and_filter_display_own_data(self):
        self.assertContains(self.client.get(reverse("dashboard")), "Demo Person")
        self.assertContains(self.client.get(reverse("jobs"), {"q": "backend"}), "Backend Developer")
        self.assertNotContains(self.client.get(reverse("applicants"), {"stage": "closed"}), "Demo Person")

    def test_owner_can_create_edit_and_delete_roles(self):
        response = self.client.post(reverse("job_create"), {"title": "Data Analyst", "team": "BI",
                                                             "description": "Review dashboard data.", "open": "on"})
        job = Job.objects.get(title="Data Analyst", owner=self.recruiter)
        self.assertRedirects(response, reverse("job_detail", args=[job.pk]))
        self.client.post(reverse("job_edit", args=[job.pk]), {"title": "Analytics Associate", "team": "BI",
                                                             "description": "Review dashboard data."})
        job.refresh_from_db()
        self.assertEqual(job.title, "Analytics Associate")
        self.assertFalse(job.open)
        self.client.get(reverse("job_delete", args=[job.pk]))
        self.assertTrue(Job.objects.filter(pk=job.pk).exists())
        self.client.post(reverse("job_delete", args=[job.pk]))
        self.assertFalse(Job.objects.filter(pk=job.pk).exists())

    def test_candidate_create_edit_manual_stage_and_delete(self):
        self.client.post(reverse("applicant_create", args=[self.job.pk]),
                         {"name": "Practice Case", "resume": "Created a Django project.", "stage": "closed"})
        item = Applicant.objects.get(name="Practice Case")
        self.assertEqual(item.stage, "new")
        page = self.client.get(reverse("applicant_detail", args=[item.pk]))
        self.assertContains(page, "Evidence to verify")
        self.assertContains(page, "Created a Django project.")
        self.assertEqual(self.client.get(reverse("stage_update", args=[item.pk])).status_code, 405)
        self.client.post(reverse("applicant_edit", args=[item.pk]),
                         {"name": "Practice Case", "resume": "Created a Django project.", "notes": "Discuss testing."})
        self.client.post(reverse("stage_update", args=[item.pk]), {"stage": "interview"})
        item.refresh_from_db()
        self.assertEqual(item.notes, "Discuss testing.")
        self.assertEqual(item.stage, "interview")
        self.client.post(reverse("applicant_delete", args=[item.pk]))
        self.assertFalse(Applicant.objects.filter(pk=item.pk).exists())

    def test_other_workspace_cannot_view_or_write(self):
        self.client.force_login(self.other)
        for route, pk in [("job_detail", self.job.pk), ("job_edit", self.job.pk), ("job_delete", self.job.pk),
                          ("applicant_create", self.job.pk), ("applicant_detail", self.applicant.pk),
                          ("applicant_edit", self.applicant.pk), ("applicant_delete", self.applicant.pk)]:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(reverse(route, args=[pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("stage_update", args=[self.applicant.pk]), {"stage": "closed"}).status_code, 404)
        self.assertEqual(self.client.post(reverse("studio"), {"job": self.job.pk, "variant": "questions"}).status_code, 404)
        self.applicant.refresh_from_db()
        self.assertEqual(self.applicant.stage, "new")

    def test_stage_writes_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.recruiter)
        response = client.post(reverse("stage_update", args=[self.applicant.pk]), {"stage": "closed"})
        self.assertEqual(response.status_code, 403)

    def test_offline_role_drafts(self):
        page = self.client.post(reverse("studio"), {"job": self.job.pk, "variant": "questions"})
        self.assertContains(page, "Offline template")
        self.assertContains(page, "Describe a task where you used Django.")
        self.assertNotContains(page, self.applicant.name)

    @override_settings(OLLAMA_MODEL="mock-model")
    @patch("workspace.nlp.build_opener")
    def test_local_draft_contains_no_applicant_data_and_is_escaped(self, open_mock):
        context_manager = open_mock.return_value.open.return_value.__enter__.return_value
        context_manager.read.return_value = json.dumps({"response": "<script>role draft</script>"}).encode()
        page = self.client.post(reverse("studio"), {"job": self.job.pk, "variant": "description"})
        req = open_mock.return_value.open.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:11434/api/generate")
        payload = req.data.decode()
        self.assertIn(self.job.title, payload)
        self.assertNotIn(self.applicant.name, payload)
        self.assertNotIn(self.applicant.resume, payload)
        self.assertContains(page, "Local Ollama")
        self.assertContains(page, "&lt;script&gt;role draft&lt;/script&gt;")

    @override_settings(OLLAMA_MODEL="mock-model")
    @patch("workspace.nlp._local_draft", side_effect=TimeoutError)
    def test_ollama_failure_falls_back(self, ignored):
        page = self.client.post(reverse("studio"), {"job": self.job.pk, "variant": "description"})
        self.assertContains(page, "Offline template (Ollama unavailable)")

    def test_evidence_uses_literal_terms_and_skips_obvious_private_lines(self):
        result = evidence("Developed a Django attendance tracker.\nNationality: example\nPhone: 9876543210")
        self.assertEqual(result, {"skills": ["Django"], "quotes": ["Developed a Django attendance tracker."]})
        self.assertNotIn("Java", evidence("JavaScript")["skills"])
