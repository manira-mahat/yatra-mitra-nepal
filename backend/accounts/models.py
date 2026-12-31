from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required.')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.full_name or self.email


class UserProfile(models.Model):
    class Gender(models.TextChoices):
        MALE = 'male', 'Male'
        FEMALE = 'female', 'Female'
        OTHER = 'other', 'Other'
        PREFER_NOT_TO_SAY = 'prefer_not_to_say', 'Prefer not to say'

    class TrekkingExperience(models.TextChoices):
        BEGINNER = 'beginner', 'Beginner'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'

    class TravelStyle(models.TextChoices):
        SOLO_FRIENDLY = 'solo_friendly', 'Solo friendly'
        SMALL_GROUP = 'small_group', 'Small group'
        FAST_PACE = 'fast_pace', 'Fast pace'
        RELAXED_PACE = 'relaxed_pace', 'Relaxed pace'

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    profile_picture = models.URLField(blank=True)
    age = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(13), MaxValueValidator(120)],
    )
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        blank=True,
    )
    home_location = models.CharField(max_length=150, blank=True)
    trekking_experience = models.CharField(
        max_length=20,
        choices=TrekkingExperience.choices,
        default=TrekkingExperience.BEGINNER,
    )
    preferred_budget_min = models.PositiveIntegerField(default=0)
    preferred_budget_max = models.PositiveIntegerField(default=0)
    travel_style = models.CharField(
        max_length=20,
        choices=TravelStyle.choices,
        blank=True,
    )
    preferred_destination = models.ForeignKey(
        'destinations.Destination',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='preferred_by_profiles',
    )
    preferred_duration_min = models.PositiveIntegerField(default=1)
    preferred_duration_max = models.PositiveIntegerField(default=1)
    preferred_travel_start = models.DateField(null=True, blank=True)
    preferred_travel_end = models.DateField(null=True, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f'{self.user.full_name} Profile'
