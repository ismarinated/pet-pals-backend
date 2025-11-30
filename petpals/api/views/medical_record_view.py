from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

import os
from django.utils.timezone import now

from io import BytesIO
from django.core.files.base import File as DjangoFile

from petpals.models.medical_record_model import *
from petpals.api.serializers.medical_record_serializer import *
from petpals.api.serializers.file_serializers import FileSerializer
from petpals.api.services.s3_services import upload_to_s3, get_from_s3, delete_from_s3
from petpals.api.services.hash_services import calculate_file_hash


@api_view(["POST", "GET"])
@permission_classes([IsAuthenticated])
def handle_pet_med_records(request, id):
    user = request.user

    if not Pet.objects.filter(pk=id, petowners__user=user).exists():
        return Response(
            {"detail": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN
        )

    if request.method == "POST":
        if MedicalRecord.objects.filter(pet=id).count() >= 10:
            return Response(
                {"detail": "Medical records limit for pet is reached"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        files = request.FILES.getlist("file")
        # if not files:
        #     return Response(
        #         {"detail": "No files uploaded"}, status=status.HTTP_400_BAD_REQUEST
        #     )

        if len(files) > 5:
            return Response(
                {"detail": "There should be no more than 5 files per medical record"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allowed_extensions = [".jpeg", ".jpg", ".pdf", ".png"]
        max_size = 20 * 1024 * 1024
        for file in files:
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in allowed_extensions:
                return Response(
                    {"detail": f"Invalid file type: {ext}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if file.size > max_size:
                return Response(
                    {"detail": "File is too large, max size is 20 MB"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        print("!", type(request.data.get("visit_date")), "!", "\n")
        med_record_data = {
            "medical_record_name" : request.data.get("name"),
            "date": request.data.get("date"),
            "description": request.data.get("description"),
            "doctor": request.data.get("doctor"),
            "clinic": request.data.get("clinic"),
            "pet": id,
            "user": user.id,
        }

        med_record_serializer = MedicalRecordSerializer(data=med_record_data)
        if not med_record_serializer.is_valid():
            return Response(
                {"status": "error", "errors": med_record_serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        med_record = med_record_serializer.save()

        urls = []

        for file in files:
            file_content = file.read()

            upload_buffer = BytesIO(file_content)
            django_file = DjangoFile(upload_buffer, name=file.name)

            url, uuid_text = upload_to_s3(django_file)

            buffer_for_hashing = BytesIO(file_content)

            file_data = {
                "name": file.name,
                "uuid_text": uuid_text,
                "upload_date": now().date(),
            }

            file_serializer = FileSerializer(
                data=file_data, context={"file_obj": buffer_for_hashing}
            )
            if not file_serializer.is_valid():
                return Response(
                    {"status": "error", "errors": file_serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            saved_file = file_serializer.save()
            MedicalRecordFiles.objects.create(med_record=med_record, file=saved_file)

            urls.append({"url": url, "filename": file.name})

        med_record_data = MedicalRecordSerializer(med_record).data
        med_record_data["urls"] = urls
        med_record_data["user_id"] = request.user.id

        return Response(med_record_data, status=status.HTTP_200_OK)

    elif request.method == "GET":
        pet = Pet.objects.get(pk=id)
        med_records = MedicalRecord.objects.filter(pet=pet)

        data = []
        for med_rec in med_records:
            urls = []
            med_files = MedicalRecordFiles.objects.filter(med_record=med_rec)
            for med_file in med_files:
                urls.append({"url": get_from_s3(med_file.file), "filename": med_file.file.name})

            med_rec_data = MedicalRecordSerializer(med_rec).data
            med_rec_data["urls"] = urls

            data.append(med_rec_data)

        return Response(data, status=status.HTTP_200_OK)


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def handle_med_record(request, id):
    user = request.user

    if not MedicalRecord.objects.filter(pk=id, pet__petowners__user=user).exists():
        return Response(
            {"detail": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN
        )

    try:
        med_record = MedicalRecord.objects.get(pk=id)
    except MedicalRecord.DoesNotExist:
        return Response(
            {"detail": "Medical record not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        med_rec_files = MedicalRecordFiles.objects.filter(med_record=med_record)

        urls = [
            {"url": get_from_s3(med_rec_file.file), "filename": med_rec_file.file.name}
            for med_rec_file in med_rec_files
        ]

        med_rec_data = MedicalRecordSerializer(med_record).data
        med_rec_data["urls"] = urls
        med_rec_data["user_id"] = request.user.id

        return Response(med_rec_data, status=status.HTTP_200_OK)

    elif request.method == "PATCH":
        files = request.FILES.getlist("file")
        # if not files:
        #     return Response(
        #         {"detail": "No files uploaded"}, status=status.HTTP_400_BAD_REQUEST
        #     )

        if len(files) > 5:
            return Response(
                {"detail": "There should be no more than 5 files per medical record"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allowed_extensions = [".jpeg", ".jpg", ".pdf", ".png"]
        max_size = 20 * 1024 * 1024
        for file in files:
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in allowed_extensions:
                return Response(
                    {"detail": f"Invalid file type: {ext}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if file.size > max_size:
                return Response(
                    {"detail": "File too large, max size is 20 MB"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        med_record_data = {
            "medical_record_name" : request.data.get("name"),
            "date": request.data.get("date"),
            "description": request.data.get("description"),
            "doctor": request.data.get("doctor"),
            "clinic": request.data.get("clinic"),
            "pet": id,
            "user": user.id,
        }
        serializer = MedicalRecordSerializer(
            med_record, data=med_rec_data, partial=True
        )

        if serializer.is_valid():
            updated_med_record = serializer.save()

            current_med_rec_files = MedicalRecordFiles.objects.filter(
                med_record=med_record
            )
            current_files_hash = {
                med_file.file.file_hash: med_file.file
                for med_file in current_med_rec_files
            }

            new_files = files
            print(len(new_files))
            new_hashes = set()
            new_file_objs = []

            for file in new_files:

                file_content = file.read()

                file_hash = calculate_file_hash(BytesIO(file_content))
                new_hashes.add(file_hash)

                if file_hash in current_files_hash:
                    continue

                upload_buffer = BytesIO(file_content)
                django_file = DjangoFile(upload_buffer, name=file.name)
                _, uuid_text = upload_to_s3(django_file)

                file_data = {
                    "name": file.name,
                    "uuid_text": uuid_text,
                    "upload_date": now().date(),
                    "file_hash": file_hash,
                }

                file_serializer = FileSerializer(data=file_data)

                if file_serializer.is_valid():
                    saved_file = file_serializer.save()
                    new_file_objs.append(saved_file)
                else:
                    return Response(
                        {"status": "error", "errors": file_serializer.errors},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            for file_hash, file_obj in current_files_hash.items():
                if file_hash not in new_hashes:
                    delete_from_s3(file_obj)
                    MedicalRecordFiles.objects.filter(
                        med_record=med_record, file=file_obj
                    ).delete()
                    file_obj.delete()

            for file_obj in new_file_objs:
                MedicalRecordFiles.objects.create(med_record=med_record, file=file_obj)

            response_data = MedicalRecordSerializer(updated_med_record).data
            response_data["urls"] = [
                {"url": get_from_s3(med_file.file), "filename": med_file.file.name}
                for med_file in MedicalRecordFiles.objects.filter(med_record=med_record)
            ]

            return Response(response_data, status=status.HTTP_200_OK)

        return Response(
            {"status": "error", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    elif request.method == "DELETE":
        med_files = MedicalRecordFiles.objects.filter(med_record=med_record)

        for med_file in med_files:
            file_obj = med_file.file

            delete_from_s3(file_obj)

            med_file.delete()
            file_obj.delete()

        med_record.delete()

        return Response({"status": "deleted"}, status=status.HTTP_204_NO_CONTENT)
