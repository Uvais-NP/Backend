from rest_framework import serializers
from .models import JobSeekerProfile, Skill, JobPosting, Application, Company, Notification, Complaint

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'

class JobSeekerProfileSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, read_only=True)
    skill_names = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = JobSeekerProfile
        fields = (
            'id', 'user', 'phone', 'location', 'bio', 'education', 
            'experience', 'portfolio_url', 'linkedin_url', 'github_url', 
            'resume', 'profile_picture', 'skills', 'skill_names', 
            'experience_years', 'current_job_title', 'gender'
        )
        read_only_fields = ('user',)

    def update(self, instance, validated_data):
        skill_names = validated_data.pop('skill_names', None)
        profile = super().update(instance, validated_data)
        if skill_names is not None:
            profile.skills.clear()
            for name in skill_names:
                skill, _ = Skill.objects.get_or_create(name=name.strip())
                profile.skills.add(skill)
        return profile

class CompanySerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, read_only=True)
    skill_names = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = Company
        fields = (
            'id', 'hr_user', 'name', 'industry', 'bio', 'logo', 'skills', 
            'skill_names', 'website', 'company_size', 'headquarters', 
            'founded_year'
        )
        read_only_fields = ('hr_user',)

    def update(self, instance, validated_data):
        skill_names = validated_data.pop('skill_names', None)
        company = super().update(instance, validated_data)
        if skill_names is not None:
            company.skills.clear()
            for name in skill_names:
                skill, _ = Skill.objects.get_or_create(name=name.strip())
                company.skills.add(skill)
        return company

class JobPostingSerializer(serializers.ModelSerializer):
    required_skills = SkillSerializer(many=True, read_only=True)
    required_skill_names = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )
    company_name = serializers.CharField(source='company.name', read_only=True)
    
    class Meta:
        model = JobPosting
        fields = (
            'id', 'hr_user', 'company', 'company_name', 'title', 'category',
            'description', 'job_type', 'location_type', 'location',
            'salary_min', 'salary_max', 'required_skills', 
            'required_skill_names', 'created_at'
        )
        read_only_fields = ('hr_user', 'company')

    def create(self, validated_data):
        skill_names = validated_data.pop('required_skill_names', [])
        job = super().create(validated_data)
        for name in skill_names:
            skill, _ = Skill.objects.get_or_create(name=name.strip())
            job.required_skills.add(skill)
        return job

    def update(self, instance, validated_data):
        skill_names = validated_data.pop('required_skill_names', None)
        job = super().update(instance, validated_data)
        if skill_names is not None:
            job.required_skills.clear()
            for name in skill_names:
                skill, _ = Skill.objects.get_or_create(name=name.strip())
                job.required_skills.add(skill)
        return job

class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job_posting.title', read_only=True)
    company_name = serializers.CharField(source='job_posting.company.name', read_only=True)
    job_seeker_name = serializers.CharField(source='job_seeker.user.get_full_name', read_only=True)
    job_seeker_email = serializers.EmailField(source='job_seeker.user.email', read_only=True)
    job_seeker_resume = serializers.FileField(source='job_seeker.resume', read_only=True)
    job_seeker_profile_picture = serializers.ImageField(source='job_seeker.profile_picture', read_only=True)
    job_seeker_bio = serializers.CharField(source='job_seeker.bio', read_only=True)
    job_seeker_id = serializers.IntegerField(source='job_seeker.id', read_only=True)
    job_category = serializers.CharField(source='job_posting.get_category_display', read_only=True)

    class Meta:
        model = Application
        fields = (
            'id', 'job_seeker', 'job_posting', 'status', 'applied_at', 
            'match_score', 'job_title', 'company_name', 'job_category',
            'job_seeker_name', 'job_seeker_email', 'job_seeker_resume',
            'job_seeker_profile_picture', 'job_seeker_bio', 'job_seeker_id'
        )
        read_only_fields = ('job_seeker', 'applied_at', 'match_score')

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ('user', 'created_at')

class ComplaintSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Complaint
        fields = ('id', 'user', 'username', 'subject', 'description', 'status', 'created_at')
        read_only_fields = ('user', 'status', 'created_at')
