
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

print("--- User List ---")
for user in User.objects.all():
    print(f"Username: {user.username}, Role: {user.role}, Email: {user.email}")
print("-----------------")
