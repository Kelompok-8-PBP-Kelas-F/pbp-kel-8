from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "is_superuser", "is_staff")
        read_only_fields = ("id", "username", "email", "is_superuser", "is_staff")


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, trim_whitespace=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        username = attrs.get("username", "").strip()
        password = attrs.get("password", "")

        if not username or not password:
            raise serializers.ValidationError(
                {"detail": "Username dan kata sandi wajib diisi."}
            )

        account = User.objects.filter(username__iexact=username).first()
        user = (
            authenticate(
                request=self.context.get("request"),
                username=account.username,
                password=password,
            )
            if account
            else None
        )

        if user is None:
            raise serializers.ValidationError(
                {"detail": "Username atau kata sandi salah."}
            )

        attrs["user"] = user
        return attrs


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=150,
        trim_whitespace=True,
        error_messages={
            "blank": "Username tidak boleh kosong.",
            "required": "Username tidak boleh kosong.",
            "max_length": "Username maksimal 150 karakter.",
        },
    )
    email = serializers.EmailField(
        required=True,
        error_messages={
            "blank": "Email tidak boleh kosong.",
            "required": "Email tidak boleh kosong.",
            "invalid": "Format email tidak valid.",
        },
    )
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        error_messages={
            "blank": "Kata sandi tidak boleh kosong.",
            "required": "Kata sandi tidak boleh kosong.",
        },
    )
    password_confirm = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        error_messages={
            "blank": "Konfirmasi kata sandi tidak boleh kosong.",
            "required": "Konfirmasi kata sandi tidak boleh kosong.",
        },
    )

    def validate_username(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Username tidak boleh kosong.")
        if User.objects.filter(username__iexact=cleaned).exists():
            raise serializers.ValidationError("Username sudah digunakan.")
        return cleaned

    def validate_email(self, value):
        cleaned = value.strip().lower()
        if User.objects.filter(email__iexact=cleaned).exists():
            raise serializers.ValidationError("Email sudah digunakan.")
        return cleaned

    def validate(self, attrs):
        password = attrs.get("password", "")
        password_confirm = attrs.get("password_confirm", "")

        if password != password_confirm:
            raise serializers.ValidationError(
                {"password_confirm": ["Konfirmasi kata sandi tidak cocok."]}
            )

        candidate = User(
            username=attrs.get("username", ""),
            email=attrs.get("email", ""),
        )
        try:
            validate_password(password, user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})

        return attrs

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
