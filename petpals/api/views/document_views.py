from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

import os
from django.utils.timezone import now

from io import BytesIO
from django.core.files.base import File as DjangoFile
from django.http import HttpResponse

from petpals.models.document_model import *
from petpals.api.serializers.document_serializer import *
from petpals.api.serializers.file_serializers import FileSerializer
from petpals.api.services.s3_services import upload_to_s3, get_from_s3, delete_from_s3, get_object_from_s3
from petpals.api.services.hash_services import calculate_file_hash


@api_view(["POST", "GET"])
@permission_classes([IsAuthenticated])
def handle_pet_documents(request, id):
    user = request.user

    if not Pet.objects.filter(pk=id, petowners__user=user).exists():
        return Response(
            {"detail": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN
        )

    if request.method == "POST":
        if Documents.objects.filter(pet=id).count() >= 30:
            return Response(
                {"detail": "Document limit for pet is reached"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        files = request.FILES.getlist("file")
        if not files:
            return Response(
                {"detail": "No files uploaded"}, status=status.HTTP_400_BAD_REQUEST
            )

        if len(files) > 5:
            return Response(
                {"detail": "There should be no more than 5 files per document"},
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

        doc_data = {
            "document_name": request.data.get("name"),
            "description": request.data.get("description"),
            "pet": id,
        }
        # doc_data = request.data
        # doc_data["pet"] = id

        doc_serializer = DocumentSerializer(data=doc_data)
        if not doc_serializer.is_valid():
            return Response(
                {"status": "error", "errors": doc_serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        document = doc_serializer.save()

        urls = []
        blobs = []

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

            DocumentsFiles.objects.create(document=document, file=saved_file)

            urls.append({"url": url, "filename": file.name})
            blobs.append(get_object_from_s3(uuid_text, file.name))

        document_data = DocumentSerializer(document).data
        document_data["urls"] = urls
        document_data["blobs"] = blobs
        document_data["user_id"] = request.user.id

        return Response(document_data, status=status.HTTP_200_OK)

    elif request.method == "GET":
        pet = Pet.objects.get(pk=id)
        documents = Documents.objects.filter(pet=pet)

        data = []
        for doc in documents:
            urls = []
            doc_files = DocumentsFiles.objects.filter(document=doc)
            for doc_file in doc_files:
                urls.append({"url": get_from_s3(doc_file.file), "filename": doc_file.file.name})

            document_data = DocumentSerializer(doc).data
            document_data["urls"] = urls

            data.append(document_data)

        return Response(data, status=status.HTTP_200_OK)


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def handle_document(request, id):
    user = request.user

    if not Documents.objects.filter(pk=id, pet__petowners__user=user).exists():
        return Response(
            {"detail": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN
        )

    try:
        document = Documents.objects.get(pk=id)
    except Documents.DoesNotExist:
        return Response(
            {"detail": "Document not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        doc_files = DocumentsFiles.objects.filter(document=document)

        urls = [
            {"url": get_from_s3(doc_file.file), "filename": doc_file.file.name}
            for doc_file in doc_files
        ]

        document_data = DocumentSerializer(document).data
        document_data["urls"] = urls
        document_data["user_id"] = request.user.id

        return Response(document_data, status=status.HTTP_200_OK)

    elif request.method == "PATCH":
        files = request.FILES.getlist("file")
        if not files:
            return Response(
                {"detail": "No files uploaded"}, status=status.HTTP_400_BAD_REQUEST
            )

        if len(files) > 5:
            return Response(
                {"detail": "There should be no more than 5 files per document"},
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

        doc_data = {
            "document_name": request.data.get("name"),
            "description": request.data.get("description"),
            "pet": id,
        }
        serializer = DocumentSerializer(document, data=doc_data, partial=True)

        if serializer.is_valid():
            updated_document = serializer.save()

            current_doc_files = DocumentsFiles.objects.filter(document=document)
            current_files_hash = {
                doc_file.file.file_hash: doc_file.file for doc_file in current_doc_files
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
                    DocumentsFiles.objects.filter(
                        document=document, file=file_obj
                    ).delete()
                    file_obj.delete()

            for file_obj in new_file_objs:
                DocumentsFiles.objects.create(document=document, file=file_obj)

            response_data = DocumentSerializer(updated_document).data
            response_data["urls"] = [
                {"url": get_from_s3(doc_file.file), "filename": doc_file.file.name}
                for doc_file in DocumentsFiles.objects.filter(document=document)
            ]

            return Response(response_data, status=status.HTTP_200_OK)

        
        return Response(
            {"status": "error", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    elif request.method == "DELETE":
        doc_files = DocumentsFiles.objects.filter(document=document)

        for doc_file in doc_files:
            file_obj = doc_file.file

            delete_from_s3(file_obj)

            doc_file.delete()
            file_obj.delete()

        document.delete()

        return Response({"status": "deleted"}, status=status.HTTP_204_NO_CONTENT)
