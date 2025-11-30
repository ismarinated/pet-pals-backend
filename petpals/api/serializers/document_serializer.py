from rest_framework import serializers

from petpals.models.document_model import *


class DocumentSerializer(serializers.ModelSerializer):
    description = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Documents
        fields = "__all__"
