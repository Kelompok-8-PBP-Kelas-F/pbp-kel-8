import io

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from marketplace.models import Category, Item


def _make_test_image_bytes(color=(180, 120, 60)):
    buffer = io.BytesIO()
    Image.new("RGB", (16, 16), color=color).save(buffer, format="PNG")
    return buffer.getvalue()


class ProfileApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="StrongPassword123!",
            first_name="Alice",
            last_name="Thrift",
        )
        self.user.profile.bio = "Suka barang vintage"
        self.user.profile.location = "Jakarta"
        self.user.profile.phone = "08123456789"
        self.user.profile.line_id = "alice_line"
        self.user.profile.save()

        self.other_user = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPassword123!",
        )
        self.token = Token.objects.create(user=self.user)
        self.category = Category.objects.create(name="Outerwear")
        self.active_item = Item.objects.create(
            seller=self.user,
            category=self.category,
            title="Jaket Denim Vintage",
            description="Kondisi sangat baik",
            price="150000.00",
            condition="preloved",
            is_available=True,
        )
        self.sold_item = Item.objects.create(
            seller=self.user,
            category=self.category,
            title="Kaos Terjual",
            description="Sudah laku",
            price="50000.00",
            condition="used",
            is_available=False,
        )

    def test_get_my_profile_requires_authentication(self):
        response = self.client.get(reverse("api_my_profile"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_my_profile_returns_user_profile_and_active_listings(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get(reverse("api_my_profile"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["username"], "alice")
        self.assertEqual(data["email"], "alice@example.com")
        self.assertEqual(data["first_name"], "Alice")
        self.assertEqual(data["last_name"], "Thrift")
        self.assertEqual(data["full_name"], "Alice Thrift")
        self.assertEqual(data["bio"], "Suka barang vintage")
        self.assertEqual(data["location"], "Jakarta")
        self.assertEqual(data["phone"], "08123456789")
        self.assertEqual(data["line_id"], "alice_line")
        self.assertTrue(data["is_owner"])
        self.assertEqual(data["listings_count"], 1)
        self.assertEqual(len(data["listings"]), 1)
        self.assertEqual(data["listings"][0]["title"], "Jaket Denim Vintage")
        self.assertEqual(data["listings"][0]["condition_display"], "Preloved")

    def test_get_public_profile_by_username_hides_email_for_other_user(self):
        response = self.client.get(
            reverse("api_user_profile", kwargs={"username": "alice"})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["username"], "alice")
        self.assertEqual(data["email"], "")
        self.assertFalse(data["is_owner"])
        self.assertEqual(data["listings_count"], 1)

    def test_get_public_profile_unknown_username_returns_404(self):
        response = self.client.get(
            reverse("api_user_profile", kwargs={"username": "tidak_ada"})
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_my_profile_updates_fields_and_avatar(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        avatar = SimpleUploadedFile(
            "avatar.png",
            _make_test_image_bytes(),
            content_type="image/png",
        )
        response = self.client.patch(
            reverse("api_my_profile"),
            {
                "first_name": "Alice Updated",
                "last_name": "Style",
                "bio": "Kolektor jaket retro",
                "location": "Bandung",
                "phone": "08999999999",
                "line_id": "alice_new",
                "avatar": avatar,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["first_name"], "Alice Updated")
        self.assertEqual(data["last_name"], "Style")
        self.assertEqual(data["full_name"], "Alice Updated Style")
        self.assertEqual(data["bio"], "Kolektor jaket retro")
        self.assertEqual(data["location"], "Bandung")
        self.assertEqual(data["phone"], "08999999999")
        self.assertEqual(data["line_id"], "alice_new")
        self.assertIsNotNone(data["avatar_url"])

        # Clean up uploaded test file
        self.user.refresh_from_db()
        if self.user.profile.avatar:
            self.user.profile.avatar.delete(save=False)

    def test_patch_my_profile_json_and_remove_avatar(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        self.user.profile.avatar = SimpleUploadedFile(
            "old.png",
            _make_test_image_bytes(),
            content_type="image/png",
        )
        self.user.profile.save()

        response = self.client.patch(
            reverse("api_my_profile"),
            {
                "first_name": "Alice JSON",
                "last_name": "Updated",
                "bio": "Bio baru",
                "location": "Surabaya",
                "phone": "08111222333",
                "line_id": "alice_json",
                "remove_avatar": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["first_name"], "Alice JSON")
        self.assertEqual(data["location"], "Surabaya")
        self.assertIsNone(data["avatar_url"])

    def test_patch_my_profile_invalid_phone_returns_400_field_error(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.patch(
            reverse("api_my_profile"),
            {"phone": "1" * 25},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("phone", response.json())
