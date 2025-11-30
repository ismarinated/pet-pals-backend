from rest_framework import serializers

from petpals.models.medical_record_model import *


class MedicalRecordSerializer(serializers.ModelSerializer):
    date = serializers.DateField(required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_blank=True)
    doctor = serializers.CharField(required=False, allow_blank=True)
    clinic = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = MedicalRecord
        fields = "__all__"

    def to_internal_value(self, data):
        if 'date' in data and data['date'] == '':
            data['date'] = None
        return super().to_internal_value(data)