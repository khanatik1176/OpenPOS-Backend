from django.contrib.auth.management.commands.createsuperuser import (
    Command as BaseCreateSuperuserCommand,
)
from django.core.management.base import CommandError
from django.db import IntegrityError

from accounts.models import User


class Command(BaseCreateSuperuserCommand):
    help = "Create the single OpenPOS superadmin account"

    def handle(self, *args, **options):
        if User.objects.filter(is_superuser=True).exists():
            existing = User.objects.filter(is_superuser=True).first()
            raise CommandError(
                f"A superadmin already exists ({existing.email}). "
                "Only one superadmin is allowed."
            )

        try:
            return super().handle(*args, **options)
        except IntegrityError as exc:
            raise CommandError(
                "Could not create superadmin. The email or username is already in use. "
                'Try a different username (e.g. "superadmin") and email.'
            ) from exc
        except ValueError as exc:
            raise CommandError(str(exc)) from exc
