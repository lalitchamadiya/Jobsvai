from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from web_admin.models import Application, Company, Job, Package, Resume, User

DEMO_PASSWORD = "DemoPass123!"


PACKAGES = [
    {
        "name": "Starter",
        "slug": "starter",
        "price": "0.00",
        "currency": "INR",
        "duration_days": 30,
        "job_post_limit": 3,
        "featured_jobs_limit": 0,
        "can_access_resumes": False,
    },
    {
        "name": "Growth",
        "slug": "growth",
        "price": "4999.00",
        "currency": "INR",
        "duration_days": 60,
        "job_post_limit": 15,
        "featured_jobs_limit": 3,
        "can_access_resumes": True,
    },
    {
        "name": "Enterprise",
        "slug": "enterprise",
        "price": "14999.00",
        "currency": "INR",
        "duration_days": 90,
        "job_post_limit": 50,
        "featured_jobs_limit": 10,
        "can_access_resumes": True,
    },
]

EMPLOYERS = [
    {
        "username": "girnar_hr",
        "email": "hr@girnartech.example.in",
        "first_name": "Neha",
        "last_name": "Dave",
        "phone": "+91 98250 11001",
        "company": {
            "name": "Girnar Tech Labs",
            "slug": "girnar-tech-labs",
            "package_slug": "growth",
            "industry": "Software & IT",
            "company_size": Company.Size.SMALL,
            "website": "https://girnartech.example.in",
            "location": "Junagadh, Gujarat",
            "description": (
                "Product engineering studio near Motibaug Road, Junagadh building web and mobile "
                "platforms for businesses across Gujarat and India."
            ),
        },
        "jobs": [
            {
                "title": "Junior Django Developer",
                "location": "Junagadh, Gujarat",
                "work_mode": Job.WorkMode.HYBRID,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.ENTRY,
                "salary_min": 240000,
                "salary_max": 420000,
                "is_featured": True,
                "description": (
                    "Join our Junagadh engineering team to build and maintain Django web apps, "
                    "REST APIs, and PostgreSQL data models for regional and international clients."
                ),
                "requirements": (
                    "0–2 years with Python and Django\n"
                    "Basic SQL / PostgreSQL knowledge\n"
                    "Comfort with HTML, Tailwind CSS, and Git"
                ),
            },
            {
                "title": "Frontend React Developer",
                "location": "Junagadh, Gujarat",
                "work_mode": Job.WorkMode.REMOTE,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.MID,
                "salary_min": 420000,
                "salary_max": 680000,
                "is_featured": False,
                "description": (
                    "Design responsive dashboards and reusable UI components for our SaaS clients "
                    "across Saurashtra. Remote-first with monthly team meetups in Junagadh."
                ),
                "requirements": (
                    "2+ years with React, JavaScript/TypeScript, and Tailwind CSS\n"
                    "Strong eye for spacing, typography, and accessibility"
                ),
            },
        ],
    },
    {
        "username": "saurashtra_infotech",
        "email": "careers@saurashtrainfotech.example.in",
        "first_name": "Krunal",
        "last_name": "Bhatt",
        "phone": "+91 98250 11002",
        "company": {
            "name": "Saurashtra Infotech",
            "slug": "saurashtra-infotech",
            "package_slug": "enterprise",
            "industry": "IT Services & Consulting",
            "company_size": Company.Size.MID,
            "website": "https://saurashtrainfotech.example.in",
            "location": "Rajkot, Gujarat",
            "description": (
                "Full-service IT consulting firm on 150 Feet Ring Road, Rajkot serving manufacturing, "
                "retail, and education clients across Saurashtra."
            ),
        },
        "jobs": [
            {
                "title": "Full Stack Python Engineer",
                "location": "Rajkot, Gujarat",
                "work_mode": Job.WorkMode.HYBRID,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.SENIOR,
                "salary_min": 650000,
                "salary_max": 1050000,
                "is_featured": True,
                "description": (
                    "Lead ERP modernization projects using Django, PostgreSQL, and modern JavaScript. "
                    "Mentor junior developers and collaborate directly with product stakeholders."
                ),
                "requirements": (
                    "4+ years in Python/Django backend systems\n"
                    "Hands-on experience with PostgreSQL optimization and Docker\n"
                    "Clear communication in English and Gujarati/Hindi"
                ),
            },
            {
                "title": "QA Automation Intern",
                "location": "Rajkot, Gujarat",
                "work_mode": Job.WorkMode.ONSITE,
                "employment_type": Job.EmploymentType.INTERNSHIP,
                "experience_level": Job.ExperienceLevel.ENTRY,
                "salary_min": 120000,
                "salary_max": 180000,
                "is_featured": False,
                "description": (
                    "Six-month paid internship learning manual testing, Playwright browser automation, "
                    "and API regression checks alongside our QA lead."
                ),
                "requirements": (
                    "Final-year CS/IT/BCA/MCA student or recent graduate\n"
                    "Attention to detail and basic scripting knowledge"
                ),
            },
        ],
    },
    {
        "username": "somnath_marine",
        "email": "jobs@somnathcoastal.example.in",
        "first_name": "Bhavesh",
        "last_name": "Rathod",
        "phone": "+91 98250 11003",
        "company": {
            "name": "Somnath Coastal Exports",
            "slug": "somnath-coastal-exports",
            "package_slug": "growth",
            "industry": "Logistics & Exports",
            "company_size": Company.Size.MID,
            "website": "https://somnathcoastal.example.in",
            "location": "Veraval, Gujarat",
            "description": (
                "Export logistics and cold-chain operations company based near Veraval Port, "
                "connecting Gir Somnath producers to global shipping lanes."
            ),
        },
        "jobs": [
            {
                "title": "Logistics & Dispatch Coordinator",
                "location": "Veraval, Gujarat",
                "work_mode": Job.WorkMode.ONSITE,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.MID,
                "salary_min": 280000,
                "salary_max": 450000,
                "is_featured": False,
                "description": (
                    "Coordinate container bookings, port documentation, and cold-storage dispatch "
                    "schedules with transporters between Veraval, Junagadh, and Mundra."
                ),
                "requirements": (
                    "2+ years in logistics, supply chain, or export documentation\n"
                    "Proficiency in Excel and ERP tracking tools"
                ),
            },
            {
                "title": "Export Documentation Specialist",
                "location": "Veraval, Gujarat",
                "work_mode": Job.WorkMode.ONSITE,
                "employment_type": Job.EmploymentType.CONTRACT,
                "experience_level": Job.ExperienceLevel.MID,
                "salary_min": 300000,
                "salary_max": 480000,
                "is_featured": False,
                "description": (
                    "Prepare customs invoices, bills of lading, and phytosanitary certificates "
                    "for international seafood and agricultural shipments."
                ),
                "requirements": (
                    "Familiarity with DGFT/ICEGATE portals and Incoterms\n"
                    "Strong accuracy under tight shipping cut-offs"
                ),
            },
        ],
    },
    {
        "username": "keshod_agro",
        "email": "talent@keshodagro.example.in",
        "first_name": "Meera",
        "last_name": "Joshi",
        "phone": "+91 98250 11004",
        "company": {
            "name": "Keshod Agro Foods Pvt Ltd",
            "slug": "keshod-agro-foods",
            "package_slug": "starter",
            "industry": "AgriTech & Food Processing",
            "company_size": Company.Size.SMALL,
            "website": "https://keshodagro.example.in",
            "location": "Keshod, Gujarat",
            "description": (
                "Regional agro-processing company in Keshod (35 km from Junagadh) producing "
                "cold-pressed groundnut oil, Gir Kesar mango pulp, and farm-direct spices."
            ),
        },
        "jobs": [
            {
                "title": "Senior Accountant (Tally & GST)",
                "location": "Keshod, Gujarat",
                "work_mode": Job.WorkMode.ONSITE,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.MID,
                "salary_min": 300000,
                "salary_max": 480000,
                "is_featured": True,
                "description": (
                    "Manage daily bookkeeping, GST/TDS filings, vendor reconciliations, and monthly "
                    "P&L reporting for our Keshod manufacturing unit and Junagadh distribution office."
                ),
                "requirements": (
                    "B.Com / M.Com with 2+ years in Tally Prime\n"
                    "Working knowledge of GST returns, e-Way bills, and payroll"
                ),
            },
            {
                "title": "Sales Territory Executive",
                "location": "Junagadh, Gujarat",
                "work_mode": Job.WorkMode.HYBRID,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.ENTRY,
                "salary_min": 220000,
                "salary_max": 360000,
                "is_featured": False,
                "description": (
                    "Grow retail distributor partnerships across Junagadh, Keshod, Vanthali, and "
                    "Dhoraji for our packaged food product lines."
                ),
                "requirements": (
                    "1+ year in FMCG field sales preferred\n"
                    "Own two-wheeler and valid Gujarat driving license"
                ),
            },
        ],
    },
    {
        "username": "jetpur_textiles",
        "email": "hr@jetpurcraft.example.in",
        "first_name": "Harsh",
        "last_name": "Trivedi",
        "phone": "+91 98250 11005",
        "company": {
            "name": "Jetpur Craft Textiles",
            "slug": "jetpur-craft-textiles",
            "package_slug": "growth",
            "industry": "Textiles & Apparel",
            "company_size": Company.Size.LARGE,
            "website": "https://jetpurcraft.example.in",
            "location": "Jetpur, Gujarat",
            "description": (
                "Modern dyeing, printing, and D2C ethnic apparel house in Jetpur (32 km from "
                "Junagadh) shipping cotton fabrics and sarees nationwide."
            ),
        },
        "jobs": [
            {
                "title": "Digital Marketing Specialist",
                "location": "Jetpur, Gujarat",
                "work_mode": Job.WorkMode.HYBRID,
                "employment_type": Job.EmploymentType.FULL_TIME,
                "experience_level": Job.ExperienceLevel.MID,
                "salary_min": 320000,
                "salary_max": 520000,
                "is_featured": False,
                "description": (
                    "Run Meta Ads, Google Shopping campaigns, and Instagram catalog launches for "
                    "our growing online ethnic-wear storefront."
                ),
                "requirements": (
                    "2+ years managing e-commerce paid ads and SEO\n"
                    "Familiarity with Shopify, GA4, and Canva"
                ),
            },
            {
                "title": "Catalog Photographer & Editor",
                "location": "Jetpur, Gujarat",
                "work_mode": Job.WorkMode.ONSITE,
                "employment_type": Job.EmploymentType.PART_TIME,
                "experience_level": Job.ExperienceLevel.ENTRY,
                "salary_min": 180000,
                "salary_max": 280000,
                "is_featured": False,
                "description": (
                    "Shoot seasonal fabric and garment lookbooks in our Jetpur studio and retouch "
                    "images for website listings and wholesale catalogs."
                ),
                "requirements": (
                    "Hands-on DSLR lighting experience\n"
                    "Proficiency with Adobe Lightroom and Photoshop"
                ),
            },
        ],
    },
]

CANDIDATES = [
    {
        "username": "aarav_patel",
        "email": "aarav.patel@example.in",
        "first_name": "Aarav",
        "last_name": "Patel",
        "phone": "+91 98251 22001",
        "resume": {
            "title": "Aarav Patel — Python & Django CV",
            "headline": "Backend Developer based in Junagadh",
            "summary": "CS graduate from Junagadh with internship experience building Django web apps, REST APIs, and PostgreSQL schemas.",
            "skills": ["Python", "Django", "PostgreSQL", "Tailwind CSS", "Git"],
            "experience_years": "1.5",
        },
    },
    {
        "username": "diya_mehta",
        "email": "diya.mehta@example.in",
        "first_name": "Diya",
        "last_name": "Mehta",
        "phone": "+91 98251 22002",
        "resume": {
            "title": "Diya Mehta — Frontend & UI CV",
            "headline": "React & Tailwind Developer from Rajkot",
            "summary": "Frontend engineer focused on clean responsive interfaces, accessibility, and fast dashboard experiences.",
            "skills": ["React", "TypeScript", "JavaScript", "Tailwind CSS", "Figma"],
            "experience_years": "3.0",
        },
    },
    {
        "username": "kabir_jadeja",
        "email": "kabir.jadeja@example.in",
        "first_name": "Kabir",
        "last_name": "Jadeja",
        "phone": "+91 98251 22003",
        "resume": {
            "title": "Kabir Jadeja — Logistics Resume",
            "headline": "Supply Chain & Dispatch Coordinator in Veraval",
            "summary": "Hands-on experience managing port dispatch schedules, transport vendors, and cold-chain export compliance.",
            "skills": ["Logistics", "Excel", "ICEGATE", "Inventory", "Vendor Management"],
            "experience_years": "3.5",
        },
    },
    {
        "username": "priya_solanki",
        "email": "priya.solanki@example.in",
        "first_name": "Priya",
        "last_name": "Solanki",
        "phone": "+91 98251 22004",
        "resume": {
            "title": "Priya Solanki — Accounting CV",
            "headline": "M.Com Accountant (Tally Prime & GST) in Keshod",
            "summary": "Detail-oriented accountant handling GST returns, TDS reconciliation, payroll, and monthly audits for SMEs.",
            "skills": ["Tally Prime", "GST", "TDS", "Excel", "Bookkeeping"],
            "experience_years": "4.0",
        },
    },
    {
        "username": "rohan_gohel",
        "email": "rohan.gohel@example.in",
        "first_name": "Rohan",
        "last_name": "Gohel",
        "phone": "+91 98251 22005",
        "resume": {
            "title": "Rohan Gohel — Digital Marketing CV",
            "headline": "Performance Marketer & Content Strategist in Jetpur",
            "summary": "Helped D2C Gujarat apparel brands grow monthly revenue using Meta Ads, Google Shopping, and SEO.",
            "skills": ["Meta Ads", "Google Ads", "SEO", "Shopify", "GA4"],
            "experience_years": "2.5",
        },
    },
]

APPLICATIONS = [
    ("aarav_patel", "junior-django-developer", Application.Status.SHORTLISTED, "Living in Junagadh and excited to contribute to Django and PostgreSQL projects locally."),
    ("aarav_patel", "full-stack-python-engineer", Application.Status.SUBMITTED, "Interested in growing into senior full-stack systems across Saurashtra."),
    ("diya_mehta", "frontend-react-developer", Application.Status.INTERVIEW, "I have 3 years of React and Tailwind experience building clean B2B dashboards."),
    ("diya_mehta", "qa-automation-intern", Application.Status.REVIEWING, "Happy to share automated UI test samples and frontend debugging work."),
    ("kabir_jadeja", "logistics-dispatch-coordinator", Application.Status.OFFERED, "Based in Veraval with direct experience handling cold-chain port dispatches."),
    ("kabir_jadeja", "export-documentation-specialist", Application.Status.REVIEWING, "Experienced with customs invoices, bills of lading, and shipping timelines."),
    ("priya_solanki", "senior-accountant-tally-gst", Application.Status.SHORTLISTED, "Currently based in Keshod with 4 years managing Tally Prime and GST filings."),
    ("priya_solanki", "sales-territory-executive", Application.Status.REJECTED, "Looking to transition into client-facing commercial operations."),
    ("rohan_gohel", "digital-marketing-specialist", Application.Status.INTERVIEW, "Scaled Instagram and Google Shopping campaigns for Jetpur ethnic wear brands."),
    ("rohan_gohel", "sales-territory-executive", Application.Status.SUBMITTED, "Familiar with retail markets in Jetpur, Dhoraji, and Junagadh."),
]


class Command(BaseCommand):
    help = "Seed 5 employer users (with verified companies and jobs) and 5 candidate users near Junagadh, Gujarat."

    @transaction.atomic
    def handle(self, *args, **options):
        packages = {}
        for pkg_data in PACKAGES:
            pkg, _ = Package.objects.update_or_create(
                slug=pkg_data["slug"],
                defaults={
                    "name": pkg_data["name"],
                    "price": pkg_data["price"],
                    "currency": pkg_data["currency"],
                    "duration_days": pkg_data["duration_days"],
                    "job_post_limit": pkg_data["job_post_limit"],
                    "featured_jobs_limit": pkg_data["featured_jobs_limit"],
                    "can_access_resumes": pkg_data["can_access_resumes"],
                    "is_active": True,
                },
            )
            packages[pkg.slug] = pkg

        jobs_by_slug = {}
        employer_count = 0
        job_count = 0

        for emp_data in EMPLOYERS:
            user, created = User.objects.get_or_create(
                username=emp_data["username"],
                defaults={
                    "email": emp_data["email"],
                    "first_name": emp_data["first_name"],
                    "last_name": emp_data["last_name"],
                    "phone": emp_data["phone"],
                    "role": User.Role.EMPLOYER,
                    "is_verified": True,
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save(update_fields=["password"])
            employer_count += 1

            comp_data = emp_data["company"]
            company, _ = Company.objects.update_or_create(
                slug=comp_data["slug"],
                defaults={
                    "owner": user,
                    "package": packages[comp_data["package_slug"]],
                    "name": comp_data["name"],
                    "industry": comp_data["industry"],
                    "company_size": comp_data["company_size"],
                    "website": comp_data["website"],
                    "location": comp_data["location"],
                    "description": comp_data["description"],
                    "is_verified": True,
                },
            )

            for job_data in emp_data["jobs"]:
                job_slug = slugify(job_data["title"])
                job, _ = Job.objects.update_or_create(
                    slug=job_slug,
                    defaults={
                        "company": company,
                        "posted_by": user,
                        "title": job_data["title"],
                        "location": job_data["location"],
                        "work_mode": job_data["work_mode"],
                        "employment_type": job_data["employment_type"],
                        "experience_level": job_data["experience_level"],
                        "salary_min": job_data["salary_min"],
                        "salary_max": job_data["salary_max"],
                        "currency": "INR",
                        "description": job_data["description"],
                        "requirements": job_data["requirements"],
                        "status": Job.Status.PUBLISHED,
                        "is_featured": job_data["is_featured"],
                    },
                )
                jobs_by_slug[job.slug] = job
                job_count += 1

        candidates_by_username = {}
        resumes_by_username = {}
        for cand_data in CANDIDATES:
            user, created = User.objects.get_or_create(
                username=cand_data["username"],
                defaults={
                    "email": cand_data["email"],
                    "first_name": cand_data["first_name"],
                    "last_name": cand_data["last_name"],
                    "phone": cand_data["phone"],
                    "role": User.Role.CANDIDATE,
                    "is_verified": True,
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save(update_fields=["password"])
            candidates_by_username[user.username] = user

            res_data = cand_data["resume"]
            resume, _ = Resume.objects.update_or_create(
                candidate=user,
                title=res_data["title"],
                defaults={
                    "headline": res_data["headline"],
                    "summary": res_data["summary"],
                    "skills": res_data["skills"],
                    "experience_years": res_data["experience_years"],
                    "is_primary": True,
                },
            )
            resumes_by_username[user.username] = resume

        app_count = 0
        for username, job_slug, status, cover_letter in APPLICATIONS:
            _, created = Application.objects.get_or_create(
                job=jobs_by_slug[job_slug],
                candidate=candidates_by_username[username],
                defaults={
                    "resume": resumes_by_username[username],
                    "status": status,
                    "cover_letter": cover_letter,
                },
            )
            if created:
                app_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(packages)} packages, {employer_count} employers/companies, "
                f"{job_count} published jobs, {len(CANDIDATES)} candidates with resumes, "
                f"and {app_count} new applications near Junagadh, Gujarat. "
                f"(Demo password: {DEMO_PASSWORD})"
            )
        )

