from django.apps import AppConfig
from django.conf import settings


class CasesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cases'

    def ready(self):
        if not settings.DEBUG:
            return

        try:
            from django.contrib.auth import get_user_model
            from django.contrib.auth.models import Group
            from django.db import DatabaseError
        except ImportError:
            return

        User = get_user_model()

        try:
            admin_group, _ = Group.objects.get_or_create(name='Admin')
            enduser_group, _ = Group.objects.get_or_create(name='EndUser')

            sample_admins = [
                ('admin1', 'AdminPass123!'),
                ('admin2', 'AdminPass123!'),
            ]
            sample_endusers = [
                ('enduser1', 'UserPass123!'),
                ('enduser2', 'UserPass123!'),
                ('enduser3', 'UserPass123!'),
                ('enduser4', 'UserPass123!'),
            ]

            for username, password in sample_admins:
                user, created = User.objects.get_or_create(username=username, defaults={
                    'is_staff': True,
                    'is_superuser': False,
                })
                if created:
                    user.set_password(password)
                    user.save()
                admin_group.user_set.add(user)

            for username, password in sample_endusers:
                user, created = User.objects.get_or_create(username=username, defaults={
                    'is_staff': False,
                    'is_superuser': False,
                })
                if created:
                    user.set_password(password)
                    user.save()
                enduser_group.user_set.add(user)
        except DatabaseError:
            return
        except Exception:
            return
