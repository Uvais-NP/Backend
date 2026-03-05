from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.core.models import Company

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    profile_picture = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'name', 'first_name', 'last_name', 'profile_picture')
        read_only_fields = ('id', 'role', 'username')

    def get_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip() or obj.username

    def get_profile_picture(self, obj):
        request = self.context.get('request')
        if obj.role == 'HR':
            company = getattr(obj, 'company', None)
            if company and company.logo:
                return request.build_absolute_uri(company.logo.url) if request else company.logo.url
        else:
            profile = getattr(obj, 'profile', None)
            if profile and profile.profile_picture:
                return request.build_absolute_uri(profile.profile_picture.url) if request else profile.profile_picture.url
        return None

    def update(self, instance, validated_data):
        # If email is updated, we also update username to keep them in sync for login
        email = validated_data.get('email')
        if email:
            instance.username = email
        return super().update(instance, validated_data)

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    company_name = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ('username', 'password', 'email', 'role', 'first_name', 'last_name', 'company_name')

    def create(self, validated_data):
        company_name = validated_data.pop('company_name', '')
        user = User.objects.create_user(**validated_data)
        
        if user.role == 'HR' and company_name:
            Company.objects.create(hr_user=user, name=company_name)
        elif user.role == 'USER':
            from apps.core.models import JobSeekerProfile
            JobSeekerProfile.objects.create(user=user)
            
        return user
