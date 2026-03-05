from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

class Skill(models.Model):
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name

class JobSeekerProfile(models.Model):
    GENDER_CHOICES = (
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    )
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    portfolio_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    experience_years = models.IntegerField(null=True, blank=True)
    current_job_title = models.CharField(max_length=100, blank=True)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    skills = models.ManyToManyField(Skill, related_name='jobseekers')
    
    def __str__(self):
        return f"Profile of {self.user.username}"

class Company(models.Model):
    hr_user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='company')
    name = models.CharField(max_length=200)
    industry = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    logo = models.ImageField(upload_to='company_logos/', null=True, blank=True)
    skills = models.ManyToManyField(Skill, related_name='companies')
    website = models.URLField(blank=True)
    company_size = models.CharField(max_length=50, blank=True)
    headquarters = models.CharField(max_length=100, blank=True)
    founded_year = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class JobPosting(models.Model):
    JOB_TYPE_CHOICES = (
        ('FULL_TIME', 'Full Time'),
        ('PART_TIME', 'Part Time'),
        ('CONTRACT', 'Contract'),
        ('INTERNSHIP', 'Internship'),
    )
    LOCATION_TYPE_CHOICES = (
        ('REMOTE', 'Remote'),
        ('HYBRID', 'Hybrid'),
        ('ONSITE', 'On-site'),
    )

    CATEGORY_CHOICES = (
        ('FRONTEND', 'Frontend Development'),
        ('BACKEND', 'Backend Development'),
        ('FULLSTACK', 'Fullstack Development'),
        ('MOBILE', 'Mobile Development'),
        ('AI_ML', 'AI & Machine Learning'),
        ('DEVOPS', 'DevOps & Cloud'),
        ('UI_UX', 'UI/UX Design'),
        ('DATA_SCIENCE', 'Data Science'),
        ('CYBERSECURITY', 'Cybersecurity'),
        ('OTHER', 'Other IT Roles'),
    )

    hr_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_postings')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs', null=True, blank=True)
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='OTHER')
    description = models.TextField()
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='FULL_TIME')
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPE_CHOICES, default='ONSITE')
    location = models.CharField(max_length=100, blank=True)
    salary_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    required_skills = models.ManyToManyField(Skill, related_name='job_postings')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Application(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    job_seeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='applications')
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='PENDING')
    applied_at = models.DateTimeField(auto_now_add=True)
    match_score = models.FloatField(default=0.0)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        old_status = None
        if not is_new:
            old_status = Application.objects.get(pk=self.pk).status

        # Calculate match score on save
        required_skills = self.job_posting.required_skills.all()
        if required_skills:
            shared_skills = self.job_seeker.skills.filter(id__in=required_skills).count()
            self.match_score = (shared_skills / required_skills.count()) * 100
        else:
            self.match_score = 100.0
        
        super().save(*args, **kwargs)

        # Trigger notification if status changed
        if not is_new and old_status != self.status:
            Notification.objects.create(
                user=self.job_seeker.user,
                title=f"Application Update: {self.job_posting.title}",
                message=f"Your application status has been updated to {self.status} by {self.job_posting.company.name}.",
            )
        
        # Notify HR on new application
        if is_new:
            Notification.objects.create(
                user=self.job_posting.hr_user,
                title=f"New Applicant: {self.job_posting.title}",
                message=f"{self.job_seeker.user.get_full_name() or self.job_seeker.user.username} has applied for your {self.job_posting.title} position.",
            )

    def __str__(self):
        return f"{self.job_seeker.user.username} -> {self.job_posting.title}"

class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"

class Complaint(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('REVIEWING', 'Reviewing'),
        ('RESOLVED', 'Resolved'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints')
    subject = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            # Notify all HR users
            hr_users = User.objects.filter(role='HR')
            for hr in hr_users:
                Notification.objects.create(
                    user=hr,
                    title=f"New Complaint: {self.subject}",
                    message=f"A new complaint has been filed by {self.user.username}.",
                )

    def __str__(self):
        return f"Complaint by {self.user.username}: {self.subject}"
