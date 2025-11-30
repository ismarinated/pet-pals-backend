from rest_framework import serializers

from petpals.models.file_model import *
from petpals.api.services.hash_services import calculate_file_hash


class FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = File
        fields = "__all__"

    def create(self, validated_data):
        file_obj = self.context.get("file_obj")

        if file_obj:
            validated_data["file_hash"] = calculate_file_hash(file_obj)

        return super().create(validated_data)
