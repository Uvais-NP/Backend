
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

email_to_reset = "ahmad521@gmail.com"
new_password = "JobSeeker123!"

user = User.objects.filter(username=email_to_reset).first()
if not user:
    user = User.objects.filter(email=email_to_reset).first()

if user:
    user.set_password(new_password)
    user.is_active = True
    user.save()
    print(f"SUCCESS: Password for {email_to_reset} reset to {new_password}")
else:
    print(f"FAILED: User {email_to_reset} not found.")
