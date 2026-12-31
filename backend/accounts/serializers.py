from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from .models import User, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            'profile_picture',
            'age',
            'gender',
            'home_location',
            'trekking_experience',
            'preferred_budget_min',
            'preferred_budget_max',
            'travel_style',
            'preferred_destination',
            'preferred_duration_min',
            'preferred_duration_max',
            'preferred_travel_start',
            'preferred_travel_end',
            'bio',
        ]

    def validate(self, attrs):
        minimum = attrs.get(
            'preferred_budget_min',
            getattr(self.instance, 'preferred_budget_min', 0),
        )
        maximum = attrs.get(
            'preferred_budget_max',
            getattr(self.instance, 'preferred_budget_max', 0),
        )
        if maximum and minimum > maximum:
            raise serializers.ValidationError({
                'preferred_budget_max':
                    'Maximum budget must be greater than or equal to minimum budget.',
            })
        return attrs


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'full_name',
            'phone',
            'profile',
        ]
        read_only_fields = ['id', 'email']


class RegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    age = serializers.IntegerField(required=False, min_value=13, max_value=120)
    gender = serializers.ChoiceField(
        choices=UserProfile.Gender.choices,
        required=False,
        allow_blank=True,
    )
    home_location = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=150,
    )
    trekking_experience = serializers.ChoiceField(
        choices=UserProfile.TrekkingExperience.choices,
        required=False,
    )
    preferred_budget_min = serializers.IntegerField(required=False, min_value=0)
    preferred_budget_max = serializers.IntegerField(required=False, min_value=0)
    travel_style = serializers.ChoiceField(
        choices=UserProfile.TravelStyle.choices,
        required=False,
        allow_blank=True,
    )
    preferred_destination = serializers.PrimaryKeyRelatedField(
        queryset=UserProfile._meta.get_field('preferred_destination').remote_field.model.objects.all(),
        required=False,
        allow_null=True,
    )
    preferred_duration_min = serializers.IntegerField(required=False, min_value=1)
    preferred_duration_max = serializers.IntegerField(required=False, min_value=1)
    preferred_travel_start = serializers.DateField(required=False, allow_null=True)
    preferred_travel_end = serializers.DateField(required=False, allow_null=True)
    bio = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return email

    def validate_full_name(self, value):
        if not value.strip():
            raise serializers.ValidationError('Full name is required.')
        return value.strip()

    def validate(self, attrs):
        password = attrs.get('password')
        password_confirm = attrs.get('password_confirm')

        if password != password_confirm:
            raise serializers.ValidationError({
                'password_confirm': 'Passwords do not match.',
            })

        try:
            validate_password(password)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': list(exc.messages)})

        minimum = attrs.get('preferred_budget_min', 0)
        maximum = attrs.get('preferred_budget_max', 0)
        if maximum and minimum > maximum:
            raise serializers.ValidationError({
                'preferred_budget_max':
                    'Maximum budget must be greater than or equal to minimum budget.',
            })
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        profile_fields = {
            field: validated_data.pop(field)
            for field in (
                'age',
                'gender',
                'home_location',
                'trekking_experience',
                'preferred_budget_min',
                'preferred_budget_max',
                'travel_style',
                'preferred_destination',
                'preferred_duration_min',
                'preferred_duration_max',
                'preferred_travel_start',
                'preferred_travel_end',
                'bio',
            )
            if field in validated_data
        }
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(
            password=password,
            **validated_data,
        )
        UserProfile.objects.create(user=user, **profile_fields)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False)

    def validate(self, attrs):
        email = attrs['email'].strip().lower()
        user = authenticate(
            request=self.context.get('request'),
            username=email,
            password=attrs['password'],
        )
        if not user:
            raise serializers.ValidationError(
                {'non_field_errors': ['Invalid email or password.']}
            )
        if not user.is_active:
            raise serializers.ValidationError(
                {'non_field_errors': ['This account is inactive.']}
            )
        attrs['user'] = user
        return attrs


class ProfileUpdateSerializer(serializers.Serializer):
    full_name = serializers.CharField(
        max_length=150,
        required=False,
    )
    phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )
    profile = UserProfileSerializer(required=False)

    def validate_full_name(self, value):
        if not value.strip():
            raise serializers.ValidationError('Full name is required.')
        return value.strip()

    @transaction.atomic
    def update(self, user, validated_data):
        for field in ('full_name', 'phone'):
            if field in validated_data:
                setattr(user, field, validated_data[field])
        user.save(update_fields=[
            field for field in ('full_name', 'phone') if field in validated_data
        ])

        profile_data = validated_data.get('profile')
        if profile_data is not None:
            profile = getattr(user, 'profile', None)
            if profile is None:
                profile = UserProfile.objects.create(user=user)
            profile_serializer = UserProfileSerializer(
                profile,
                data=profile_data,
                partial=True,
            )
            profile_serializer.is_valid(raise_exception=True)
            profile_serializer.save()
        return user
