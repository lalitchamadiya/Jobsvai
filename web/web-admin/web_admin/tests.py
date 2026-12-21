from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .models import Application, Company, Job, Package, Resume, User


class ModelRelationshipTests(TestCase):
    def setUp(self):
        self.employer = User.objects.create_user(
            username="employer_acme",
            email="hr@acme.test",
            password="strong-password-123",
            role=User.Role.EMPLOYER,
        )
        self.candidate = User.objects.create_user(
            username="candidate_jane",
            email="jane@example.test",
            password="strong-password-123",
            role=User.Role.CANDIDATE,
        )
        self.package = Package.objects.create(
            name="Growth",
            slug="growth",
            price="149.00",
            job_post_limit=15,
            can_access_resumes=True,
        )
        self.company = Company.objects.create(
            owner=self.employer,
            package=self.package,
            name="Acme Systems",
            slug="acme-systems",
            location="Remote",
            is_verified=True,
        )
        self.job = Job.objects.create(
            company=self.company,
            posted_by=self.employer,
            title="Backend Developer",
            slug="backend-developer",
            location="Remote",
            description="Build and maintain Django services.",
            status=Job.Status.PUBLISHED,
        )
        self.resume = Resume.objects.create(
            candidate=self.candidate,
            title="Backend Engineering CV",
            skills=["Python", "Django", "PostgreSQL"],
            experience_years=3.5,
            is_primary=True,
        )

    def test_table_names_match_schema(self):
        self.assertEqual(User._meta.db_table, "users")
        self.assertEqual(Job._meta.db_table, "web_jobs")
        self.assertEqual(Application._meta.db_table, "web_applications")
        self.assertEqual(Company._meta.db_table, "web_companies")
        self.assertEqual(Resume._meta.db_table, "web_resumes")
        self.assertEqual(Package._meta.db_table, "web_packages")

    def test_application_links_job_candidate_and_resume(self):
        application = Application.objects.create(
            job=self.job,
            candidate=self.candidate,
            resume=self.resume,
            cover_letter="Excited to join Acme Systems.",
        )
        self.assertEqual(application.job.company, self.company)
        self.assertEqual(self.company.package, self.package)
        self.assertEqual(self.candidate.applications.count(), 1)

        with self.assertRaises(IntegrityError):
            Application.objects.create(job=self.job, candidate=self.candidate)


class CoreRoutesTests(TestCase):
    def setUp(self):
        self.employer = User.objects.create_user(
            username="employer_one",
            email="emp@acme.test",
            password="StrongPassword123!",
            role=User.Role.EMPLOYER,
        )
        self.candidate = User.objects.create_user(
            username="candidate_one",
            email="cand@example.test",
            password="StrongPassword123!",
            role=User.Role.CANDIDATE,
        )
        self.company = Company.objects.create(
            owner=self.employer,
            name="Acme Corp",
            slug="acme-corp",
            location="Remote",
            is_verified=True,
        )
        self.job = Job.objects.create(
            company=self.company,
            posted_by=self.employer,
            title="Senior Python Engineer",
            slug="senior-python-engineer",
            location="Remote",
            work_mode=Job.WorkMode.REMOTE,
            employment_type=Job.EmploymentType.FULL_TIME,
            salary_min=80000,
            salary_max=110000,
            description="Own backend APIs and services.",
            requirements="3+ years with Django.",
            status=Job.Status.PUBLISHED,
        )

    def test_public_home_renders_base_template_and_jobs(self):
        response = self.client.get(reverse("public_website:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jobsvai")
        self.assertContains(response, "css/app.css")
        self.assertContains(response, "Senior Python Engineer")

    def test_public_home_filters(self):
        res = self.client.get(reverse("public_website:home"), {"work_mode": "onsite"})
        self.assertNotContains(res, "Senior Python Engineer")
        res = self.client.get(reverse("public_website:home"), {"work_mode": "remote", "q": "Python"})
        self.assertContains(res, "Senior Python Engineer")

    def test_job_detail_page(self):
        res = self.client.get(reverse("public_website:job_detail", args=[self.job.slug]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Own backend APIs and services.")
        self.assertContains(res, "3+ years with Django.")

    def test_panel_routes_redirect_when_anonymous(self):
        for route in ("candidate_panel:overview", "employer_panel:overview"):
            response = self.client.get(reverse(route))
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse("login"), response["Location"])

    def test_panel_routes_render_for_roles(self):
        self.client.force_login(self.candidate)
        res = self.client.get(reverse("candidate_panel:overview"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Candidate dashboard")

        self.client.force_login(self.employer)
        res = self.client.get(reverse("employer_panel:overview"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Employer dashboard")
        self.assertContains(res, "Employer Dashboard")

    def test_auth_pages_and_registration_flow(self):
        login_res = self.client.get(reverse("login"))
        self.assertEqual(login_res.status_code, 200)
        self.assertContains(login_res, "Welcome back")

        reg_res = self.client.get(reverse("register"))
        self.assertEqual(reg_res.status_code, 200)
        self.assertContains(reg_res, "Find jobs &amp; track applications")
        self.assertContains(reg_res, "Post roles &amp; hire talent")

        # Duplicate email differing only in case is rejected cleanly
        dup_res = self.client.post(
            reverse("register"),
            {
                "username": "new_user_1",
                "email": "CAND@EXAMPLE.TEST",
                "role": "candidate",
                "password1": "VeryStrongPass99!",
                "password2": "VeryStrongPass99!",
            },
        )
        self.assertEqual(dup_res.status_code, 200)
        self.assertContains(dup_res, "already exists")
        self.assertContains(dup_res, 'aria-invalid="true"')

        # Valid registration signs in and redirects to employer dashboard
        ok_res = self.client.post(
            reverse("register"),
            {
                "username": "fresh_employer",
                "email": "fresh@corp.test",
                "role": "employer",
                "password1": "VeryStrongPass99!",
                "password2": "VeryStrongPass99!",
            },
        )
        self.assertRedirects(ok_res, reverse("employer_panel:overview"))

    def test_login_redirects_by_role(self):
        res = self.client.post(
            reverse("login"),
            {"username": "candidate_one", "password": "StrongPassword123!"},
        )
        self.assertRedirects(res, reverse("candidate_panel:overview"))
        self.client.post(reverse("logout"))

        res = self.client.post(
            reverse("login"),
            {"username": "employer_one", "password": "StrongPassword123!"},
        )
        self.assertRedirects(res, reverse("employer_panel:overview"))

    def test_candidate_resume_and_apply_withdraw_flow(self):
        self.client.force_login(self.candidate)
        res = self.client.post(
            reverse("candidate_panel:resume_create"),
            {
                "title": "Main CV",
                "headline": "Python Dev",
                "experience_years": "4",
                "skills": "Python, Django, Postgres",
                "is_primary": "1",
            },
        )
        self.assertRedirects(res, reverse("candidate_panel:overview"))
        self.assertEqual(Resume.objects.filter(candidate=self.candidate).count(), 1)

        res = self.client.post(
            reverse("candidate_panel:apply", args=[self.job.id]),
            {"cover_letter": "Excited to apply."},
        )
        self.assertRedirects(res, reverse("candidate_panel:overview"))
        app = Application.objects.get(job=self.job, candidate=self.candidate)
        self.assertIsNotNone(app.resume)

        # Home page reflects applied state
        home_res = self.client.get(reverse("public_website:home"))
        self.assertContains(home_res, "Applied")

        # Withdraw application
        res = self.client.post(reverse("candidate_panel:withdraw_application", args=[app.id]))
        self.assertRedirects(res, reverse("candidate_panel:overview"))
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.WITHDRAWN)

        # Employer cannot overwrite a withdrawn application
        self.client.force_login(self.employer)
        self.client.post(
            reverse("employer_panel:update_application", args=[app.id]),
            {"status": Application.Status.SHORTLISTED},
        )
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.WITHDRAWN)

    def test_employer_job_lifecycle_and_validation(self):
        self.client.force_login(self.employer)
        # Invalid salary range rejected
        bad_res = self.client.post(
            reverse("employer_panel:job_create"),
            {
                "title": "QA Engineer",
                "location": "Remote",
                "description": "Test things thoroughly.",
                "salary_min": "120000",
                "salary_max": "80000",
            },
        )
        self.assertRedirects(bad_res, reverse("employer_panel:overview"))
        self.assertFalse(Job.objects.filter(title="QA Engineer").exists())

        # Close and reopen existing published job
        self.client.post(
            reverse("employer_panel:job_toggle_status", args=[self.job.id]),
            {"action": "close"},
        )
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, Job.Status.CLOSED)

        self.client.post(
            reverse("employer_panel:job_toggle_status", args=[self.job.id]),
            {"action": "reopen"},
        )
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, Job.Status.PUBLISHED)

    def test_health_endpoint_returns_ok(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
