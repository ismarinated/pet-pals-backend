from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from petpals.models.pet_model import *
from petpals.api.serializers.pet_serializer import PetSerializer


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def add_pet(request):
    if PetOwners.objects.filter(user=request.user).count() >= 5:
        return Response(
            {"detail": "Pets limit for user is reached"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer = PetSerializer(data=request.data)

    if serializer.is_valid():
        pet = serializer.save()
        pet_data = PetSerializer(pet).data

        PetOwners.objects.create(user=request.user, pet=pet)

        return Response(pet_data, status=status.HTTP_200_OK)

    return Response(
        {"status": "error", "errors": serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_genders(request):
    data = list(Genders.objects.all().values("id", "name"))
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_user_pets(request):
    pet_owners = PetOwners.objects.filter(user=request.user)
    pets = [pet_owner.pet for pet_owner in pet_owners]

    serializer = PetSerializer(pets, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def handle_pet(request, id):
    if not PetOwners.objects.filter(user=request.user, pet=id).exists():
        return Response(
            {"status": "error", "errors": "Unauthorized access"},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        pet = Pet.objects.get(pk=id)
    except Pet.DoesNotExist:
        return Response({"error": "Pet not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        serializer = PetSerializer(pet)
        return Response(serializer.data)

    elif request.method == "PATCH":
        serializer = PetSerializer(pet, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        pet.delete()
        return Response({"status": "deleted"}, status=status.HTTP_204_NO_CONTENT)
