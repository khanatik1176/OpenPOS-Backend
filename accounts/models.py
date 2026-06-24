from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def _get_role(self, slug):
        try:
            return Role.objects.get(slug=slug)
        except Role.DoesNotExist as exc:
            raise ValueError(
                f'Role "{slug}" does not exist. Run: python manage.py seed_data'
            ) from exc

    def _validate_unique(self, email, username):
        if self.model.objects.filter(email=email).exists():
            raise ValueError(
                f'A user with email "{email}" already exists. Use a different email.'
            )
        if self.model.objects.filter(username=username).exists():
            raise ValueError(
                f'Username "{username}" is already taken. Use a different username '
                f'(e.g. "superadmin").'
            )

    def create_user(self, email, password=None, username=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        if username is None:
            username = email.split("@")[0]

        self._validate_unique(email, username)
        extra_fields.setdefault("role", self._get_role("user"))

        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, username=None, **extra_fields):
        if self.model.objects.filter(is_superuser=True).exists():
            raise ValueError(
                "A superadmin already exists. Only one superadmin is allowed."
            )

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields["role"] = self._get_role("superadmin")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, username, **extra_fields)


class User(AbstractUser):
    email = models.EmailField(unique=True)
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="users",
    )
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    @property
    def is_superadmin(self):
        return self.is_superuser or (
            self.role and self.role.slug == "superadmin"
        )

    @property
    def is_admin(self):
        return self.role and self.role.slug == "admin"

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        if self.is_superuser and self.role_id is None:
            superadmin_role = Role.objects.filter(slug="superadmin").first()
            if superadmin_role:
                self.role = superadmin_role
        super().save(*args, **kwargs)
