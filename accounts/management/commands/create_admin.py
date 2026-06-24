from django.core.management.base import BaseCommand

from accounts.models import Role, User


class Command(BaseCommand):
    help = "Create an admin user for OpenPOS (superadmin only via createsuperuser)"

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--password", required=True)
        parser.add_argument("--username", default="admin")

    def handle(self, *args, **options):
        email = options["email"]
        password = options["password"]
        username = options["username"]

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f"User {email} already exists."))
            return

        admin_role = Role.objects.get(slug="admin")
        user = User.objects.create_user(
            email=email,
            username=username,
            password=password,
            role=admin_role,
            is_staff=True,
        )
        self.stdout.write(self.style.SUCCESS(f"Admin user created: {user.email}"))
