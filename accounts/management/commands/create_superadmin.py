from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError

from accounts.models import User


class Command(BaseCommand):
    help = "Create the single OpenPOS superadmin (non-interactive)"

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--password", required=True)
        parser.add_argument("--username", default="superadmin")

    def handle(self, *args, **options):
        email = options["email"]
        password = options["password"]
        username = options["username"]

        if User.objects.filter(is_superuser=True).exists():
            existing = User.objects.filter(is_superuser=True).first()
            raise CommandError(
                f"A superadmin already exists ({existing.email}). "
                "Only one superadmin is allowed."
            )

        try:
            user = User.objects.create_superuser(
                email=email,
                username=username,
                password=password,
            )
        except (ValueError, IntegrityError) as exc:
            raise CommandError(str(exc)) from exc

        self.stdout.write(
            self.style.SUCCESS(
                f"Superadmin created: {user.email} (username: {user.username})"
            )
        )
