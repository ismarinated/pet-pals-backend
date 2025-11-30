from rest_framework import serializers
from django.contrib.auth.hashers import make_password

from petpals.models.user_model import *


class UserSerializer(serializers.ModelSerializer):
    role = serializers.PrimaryKeyRelatedField(
        queryset=Roles.objects.all(), required=False
    )
    middle_name = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    tg_user_id = serializers.CharField(required=False, allow_blank=True)
    tg_username = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = "__all__"
        extra_kwargs = {
            "password": {"write_only": True},
            # 'role': {'required': False, 'allow_null': True}
        }

    def create(self, validated_data):
        user = User(**validated_data)

        user.role = Roles.objects.get(pk=1)
        user.set_password(validated_data["password"])
        user.full_clean()
        user.save()
        validated_data["role"] = Roles.objects.get(pk=1)
        validated_data["password"] = make_password(validated_data["password"])

        return user
