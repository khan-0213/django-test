#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input

if [[ "${SEED_DEMO:-1}" == "1" ]]; then
  python manage.py seed_demo
fi

if [[ -n "${DJANGO_SUPERUSER_USERNAME:-}" && -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]]; then
  python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
User = get_user_model()
u = os.environ['DJANGO_SUPERUSER_USERNAME']
p = os.environ['DJANGO_SUPERUSER_PASSWORD']
e = os.environ.get('DJANGO_SUPERUSER_EMAIL', '')
user, created = User.objects.get_or_create(
    username=u,
    defaults={'email': e, 'is_staff': True, 'is_superuser': True},
)
user.is_staff = True
user.is_superuser = True
if e:
    user.email = e
user.set_password(p)
user.save()
print(f'Superuser tayyor: {u} (yangi={created})')
"
fi
