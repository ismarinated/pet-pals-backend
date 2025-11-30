from rest_framework import serializers

from petpals.models.pet_model import *


class PetSerializer(serializers.ModelSerializer):
    gender = serializers.PrimaryKeyRelatedField(
        queryset=Genders.objects.all(), required=False
    )
    breed = serializers.CharField(required=False, allow_blank=True)
    birth_date = serializers.DateField(required=False, allow_null=True)
    chip_number = serializers.IntegerField(required=False, allow_null=True)
    mark_number = serializers.CharField(required=False, allow_blank=True)
    is_sterilized = serializers.BooleanField(required=False, allow_null=True)
    weight = serializers.FloatField(required=False, allow_null=True)

    class Meta:
        model = Pet
        fields = "__all__"

    def create(self, validated_data):
        if "gender" not in validated_data:
            validated_data["gender"] = Genders.objects.get(pk=3)

        return super().create(validated_data)
