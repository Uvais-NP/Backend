
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.core.models import JobSeekerProfile, Company, JobPosting, Application, Notification, Complaint

User = get_user_model()

keep_emails = ["ahmad521@gmail.com", "npuvais2@gmail.com"]

print("--- Data Cleanup ---")

# Delete applications for users being deleted
users_to_delete = User.objects.exclude(username__in=keep_emails).exclude(email__in=keep_emails)
user_count = users_to_delete.count()

for user in users_to_delete:
    print(f"Deleting user: {user.username}")
    user.delete()

print(f"Deleted {user_count} users.")

# Also cleanup any orphaned data if necessary
# (Django cascade should handle most of it, but let's be sure)
print("--------------------")
