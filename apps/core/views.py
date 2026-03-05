from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import JobSeekerProfile, Skill, JobPosting, Application, Company, Notification, Complaint
from .serializers import (
    JobSeekerProfileSerializer, SkillSerializer, 
    JobPostingSerializer, ApplicationSerializer, CompanySerializer,
    NotificationSerializer, ComplaintSerializer
)
from .permissions import IsHR, IsHRorReadOnly

class ProfileViewSet(viewsets.ModelViewSet):
    serializer_class = JobSeekerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return JobSeekerProfile.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
        if request.method == 'GET':
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Company.objects.filter(hr_user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(hr_user=self.request.user)

    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        company, created = Company.objects.get_or_create(hr_user=request.user)
        if request.method == 'GET':
            serializer = self.get_serializer(company)
            return Response(serializer.data)
        
        serializer = self.get_serializer(company, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class JobPostingViewSet(viewsets.ModelViewSet):
    queryset = JobPosting.objects.all()
    serializer_class = JobPostingSerializer
    permission_classes = [permissions.IsAuthenticated, IsHRorReadOnly]

    def get_queryset(self):
        # Every HR can access all Jobs posted
        return JobPosting.objects.all()

    def perform_create(self, serializer):
        if self.request.user.role != 'HR':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only HR can post jobs.")
        
        company = getattr(self.request.user, 'company', None)
        title = serializer.validated_data.get('title')
        
        # Duplicate Prevention: Check if same title exists for the same company
        existing_job = JobPosting.objects.filter(company=company, title=title).first()
        if existing_job:
            serializer.instance = existing_job
            serializer.save(hr_user=self.request.user) # Optionally update the last HR who modified it
        else:
            serializer.save(hr_user=self.request.user, company=company)

    @action(detail=True, methods=['get'])
    def match_analytics(self, request, pk=None):
        job = self.get_object()
        apps = Application.objects.filter(job_posting=job)
        
        # Skill Radar Chart Data
        required_skills = job.required_skills.all()
        skill_counts = {}
        for skill in required_skills:
            count = apps.filter(job_seeker__skills=skill).count()
            skill_counts[skill.name] = count

        # Status Distribution (Pie Chart)
        status_counts = {
            'PENDING': apps.filter(status='PENDING').count(),
            'SHORTLISTED': apps.filter(status='SHORTLISTED').count(),
            'REJECTED': apps.filter(status='REJECTED').count(),
        }

        return Response({
            "skill_radar": skill_counts,
            "status_pie": status_counts,
            "total_applicants": apps.count()
        })

    @action(detail=False, methods=['get'])
    def global_skill_popularity(self, request):
        skills = Skill.objects.all()
        data = []
        for skill in skills:
            data.append({
                "name": skill.name,
                "count": JobSeekerProfile.objects.filter(skills=skill).count()
            })
        data = sorted(data, key=lambda x: x['count'], reverse=True)
        return Response(data[:10])

class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Application.objects.all()
        if self.request.user.role == 'HR':
            # HR can see all applications
            skill_filter = self.request.query_params.get('skill')
            if skill_filter:
                qs = qs.filter(job_seeker__skills__name__icontains=skill_filter)
        else:
            qs = qs.filter(job_seeker__user=self.request.user)
        
        if self.request.user.role == 'HR':
            qs = qs.order_by('-match_score')
            
        return qs

    def perform_create(self, serializer):
        if self.request.user.role != 'USER':
             raise Response({"detail": "Only Job Seekers can apply for jobs."}, status=status.HTTP_403_FORBIDDEN)
        profile = JobSeekerProfile.objects.get(user=self.request.user)
        if not profile.resume:
            from rest_framework.exceptions import ValidationError
            raise ValidationError("You must upload a resume in your profile before applying for jobs.")
        serializer.save(job_seeker=profile)

    @action(detail=True, methods=['get'])
    def missing_skills(self, request, pk=None):
        app = self.get_object()
        job_skills = set(app.job_posting.required_skills.all())
        user_skills = set(app.job_seeker.skills.all())
        missing = job_skills - user_skills
        return Response({
            "missing_skills": [s.name for s in missing],
            "match_score": app.match_score
        })
class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"detail": "All notifications marked as read."}, status=status.HTTP_200_OK)

class ComplaintViewSet(viewsets.ModelViewSet):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'HR':
            return Complaint.objects.all().order_by('-created_at')
        return Complaint.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
