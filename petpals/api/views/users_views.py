from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated

from petpals.models.user_model import User
from petpals.api.serializers.users_serializers import UserSerializer
from petpals.api.services.hash_services import is_telegram_auth_valid


@api_view(["POST"])
def sign_up(request):
    if User.objects.count() >= 100:
        return Response(
            {"status": "error", "errors": "Users limit is reached"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer = UserSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response({"status": "success"}, status=status.HTTP_201_CREATED)

    return Response(
        {"status": "error", "errors": serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["POST"])
def sign_in(request):
    email = request.data.get("email")
    password = request.data.get("password")

    if not email or not password:
        return Response(
            {"detail": "Email and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(request, email=email, password=password)

    if user is not None:
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }
        )

    return Response(
        {"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def handle_user(request):
    if request.method == "GET":
        user = request.user

        user_data = {
            "first_name": user.first_name,
            "middle_name": user.middle_name,
            "last_name": user.last_name,
            "phone": user.phone,
            "email": user.email,
            "tg_username": user.tg_username,
        }
        return Response(user_data)

    elif request.method == "PATCH":
        serializer = UserSerializer(request.user, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(
            {"status": "error", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )


@api_view(["POST", "DELETE"])
@permission_classes([IsAuthenticated])
def handle_user_telegram(request):
    user = request.user

    if request.method == "POST":
        data = request.data

        if not is_telegram_auth_valid(data.copy()):
            return Response(
                {"status": "error", "errors": "Hash is not valid"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.tg_user_id = data.get("id")
        user.tg_username = data.get("username")
        user.save()

        return Response({"status": "success"}, status=status.HTTP_200_OK)

    elif request.method == "DELETE":
        # Might cause error as model fields have blank=True attributes
        user.tg_user_id = None
        user.tg_username = None
        user.save()

        return Response({"status": "success"}, status=status.HTTP_204_NO_CONTENT)
