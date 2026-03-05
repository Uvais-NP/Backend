
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

emails = ["ahmad521@gmail.com", "npuvais2@gmail.com"]

print("--- User Search Result ---")
for email_to_find in emails:
    user = User.objects.filter(username=email_to_find).first()
    if not user:
        user = User.objects.filter(email=email_to_find).first()
    
    if user:
        print(f"FOUND: Email={user.email}, Username={user.username}, Role={user.role}")
    else:
        print(f"NOT FOUND: {email_to_find}")
print("--------------------------")
