import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from apps.core.models import JobPosting, Company, Skill
from apps.accounts.models import User
from django.db import transaction

def seed_jobs():
    print("Starting seeding process...")
    hr_users = User.objects.filter(role='HR')
    print(f"Found {hr_users.count()} HR users.")
    
    if not hr_users.exists():
        print("No HR users found to seed jobs for.")
        return

    # Prepare Skills
    skills_data = [
        "React", "Next.js", "TypeScript", "Django", "PostgreSQL", 
        "Figma", "UI Design", "UX Research", "Tailwind CSS", 
        "AWS", "Docker", "REST API", "GraphQL", "DevOps", "Cybersecurity"
    ]
    skills = {}
    for name in skills_data:
        skill, created = Skill.objects.get_or_create(name=name)
        skills[name] = skill
        if created:
            print(f"Created skill: {name}")

    jobs_to_create = [
        {
            "title": "Senior UI/UX Designer",
            "category": "UI_UX",
            "description": "Create high-fidelity prototypes and conduct user research for our next-generation platform.",
            "job_type": "FULL_TIME",
            "location_type": "REMOTE",
            "salary_min": 85000,
            "salary_max": 130000,
            "required_skills": ["Figma", "UI Design", "UX Research"]
        },
        {
            "title": "Full Stack Web Developer",
            "category": "FULLSTACK",
            "description": "Build scalable web applications using Next.js and Django.",
            "job_type": "FULL_TIME",
            "location_type": "HYBRID",
            "salary_min": 95000,
            "salary_max": 150000,
            "required_skills": ["Next.js", "Django", "TypeScript", "PostgreSQL"]
        },
        {
            "title": "Backend Engineer",
            "category": "BACKEND",
            "description": "Design and optimize high-performance backend APIs and microservices.",
            "job_type": "FULL_TIME",
            "location_type": "ONSITE",
            "salary_min": 100000,
            "salary_max": 160000,
            "required_skills": ["Django", "PostgreSQL", "REST API", "Docker"]
        },
        {
            "title": "Frontend React Specialist",
            "category": "FRONTEND",
            "description": "Focus on building pixel-perfect, accessible React components and complex state management.",
            "job_type": "CONTRACT",
            "location_type": "REMOTE",
            "salary_min": 70000,
            "salary_max": 110000,
            "required_skills": ["React", "TypeScript", "Tailwind CSS"]
        },
        {
            "title": "Cloud DevOps Architect",
            "category": "DEVOPS",
            "description": "Manage our AWS infrastructure, CI/CD pipelines, and Kubernetes clusters.",
            "job_type": "FULL_TIME",
            "location_type": "REMOTE",
            "salary_min": 120000,
            "salary_max": 180000,
            "required_skills": ["AWS", "Docker", "DevOps"]
        },
        {
            "title": "AI/ML Research Engineer",
            "category": "AI_ML",
            "description": "Develop and deploy advanced machine learning models for predictive analytics.",
            "job_type": "FULL_TIME",
            "location_type": "HYBRID",
            "salary_min": 130000,
            "salary_max": 200000,
            "required_skills": ["PostgreSQL", "REST API"]
        },
        {
            "title": "Mobile App Developer (React Native)",
            "category": "MOBILE",
            "description": "Create cross-platform mobile experiences for iOS and Android.",
            "job_type": "FULL_TIME",
            "location_type": "REMOTE",
            "salary_min": 90000,
            "salary_max": 140000,
            "required_skills": ["React", "TypeScript"]
        },
        {
            "title": "Cybersecurity Analyst",
            "category": "CYBERSECURITY",
            "description": "Protect our infrastructure from threats and conduct regular security audits.",
            "job_type": "FULL_TIME",
            "location_type": "ONSITE",
            "salary_min": 110000,
            "salary_max": 160000,
            "required_skills": ["AWS", "Docker", "REST API"]
        },
        {
            "title": "Data Scientist",
            "category": "DATA_SCIENCE",
            "description": "Turn complex data into actionable insights and beautiful visualizations.",
            "job_type": "FULL_TIME",
            "location_type": "HYBRID",
            "salary_min": 105000,
            "salary_max": 165000,
            "required_skills": ["PostgreSQL", "AWS"]
        }
    ]

    with transaction.atomic():
        for hr in hr_users:
            print(f"Processing HR User: {hr.username}")
            # Ensure company exists
            company, created = Company.objects.get_or_create(
                hr_user=hr,
                defaults={
                    "name": f"{hr.username}'s Collaborative",
                    "industry": "Technology and Software"
                }
            )
            if created:
                print(f"Created company for {hr.username}")
            
            for job_data in jobs_to_create:
                # Check if job already exists to avoid duplicates
                if JobPosting.objects.filter(hr_user=hr, title=job_data["title"]).exists():
                    print(f"Job '{job_data['title']}' already exists for {hr.username}, skipping.")
                    continue
                
                temp_data = job_data.copy()
                skills_list = temp_data.pop("required_skills")
                job = JobPosting.objects.create(
                    hr_user=hr,
                    company=company,
                    **temp_data
                )
                for s_name in skills_list:
                    job.required_skills.add(skills[s_name])
                print(f"Created job: {job.title} for {hr.username}")
                
    print("Seeding completed successfully.")

if __name__ == "__main__":
    seed_jobs()
else:
    seed_jobs()
