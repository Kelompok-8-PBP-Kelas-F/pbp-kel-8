from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import UserProfile
from .serializers import UserProfileSerializer, UserProfileUpdateSerializer


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def api_my_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "GET":
        serializer = UserProfileSerializer(
            profile, context={"request": request}
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    update_serializer = UserProfileUpdateSerializer(
        profile,
        data=request.data,
        partial=(request.method == "PATCH"),
    )
    update_serializer.is_valid(raise_exception=True)
    updated_profile = update_serializer.save()
    response_serializer = UserProfileSerializer(
        updated_profile, context={"request": request}
    )
    return Response(response_serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([AllowAny])
def api_user_profile(request, username):
    target_user = get_object_or_404(User, username=username)
    profile, _ = UserProfile.objects.get_or_create(user=target_user)
    serializer = UserProfileSerializer(profile, context={"request": request})
    return Response(serializer.data, status=status.HTTP_200_OK)
