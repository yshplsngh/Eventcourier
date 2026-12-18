from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, google_sub, **extra_fields):
        return self.create(
            email=self.normalize_email(email),
            google_sub=google_sub,
            **extra_fields,
        )


class User(AbstractBaseUser):
    password = None  # no password: users sign in with Google only

    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255, blank=True)  # display name from Google
    # Google's permanent account id ("sub"). This is the real identity, not the email.
    google_sub = models.CharField(max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    USERNAME_FIELD = "email"

    objects = UserManager()

    def __str__(self):
        return self.email
