from django.test import TestCase
from petpals.models.user_model import User, Roles
from petpals.api.serializers.users_serializers import UserSerializer
from django.core.exceptions import ValidationError

class UserSerializerTest(TestCase):
    def setUp(self):
        self.role = Roles.objects.create(title='Пользователь', name='user')

    def test_valid_data(self):
        data = {
            "first_name": "Иван",
            "middle_name": "Иванович",
            "last_name": "Петров",
            "phone": "+79111234567",
            "email": "ivan.petrov@example.com",
            "password": "StrongPass1",
            "role": self.role.pk,
            "tg_user_id": "123456",
            "tg_username": "ivan_petrov",
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_invalid_email(self):
        data = {
            "first_name": "Иван",
            "last_name": "Петров",
            "email": "invalid-email",
            "password": "StrongPass1",
            "role": self.role.pk,
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        with self.assertRaises(ValidationError) as cm:
            serializer.save()
        self.assertIn("email", cm.exception.message_dict)

    def test_invalid_phone(self):
        data = {
            "first_name": "Иван",
            "last_name": "Петров",
            "email": "ivan.petrov@example.com",
            "password": "StrongPass1",
            "phone": "123abc",
            "role": self.role.pk,
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        with self.assertRaises(ValidationError) as cm:
            serializer.save()
        self.assertIn("phone", cm.exception.message_dict)

    def test_invalid_name(self):
        data = {
            "first_name": "Иван123",
            "last_name": "Петров",
            "email": "ivan.petrov@example.com",
            "password": "StrongPass1",
            # "role": self.role.pk,
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        with self.assertRaises(ValidationError) as cm:
            serializer.save()
        self.assertIn("first_name", cm.exception.message_dict)

    def test_invalid_password(self):
        data = {
            "first_name": "Иван",
            "last_name": "Петров",
            "email": "ivan.petrov@example.com",
            "password": "weakpass",
            # "role": self.role.pk,
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        with self.assertRaises(ValidationError) as cm:
            serializer.save()
        self.assertIn("password", cm.exception.message_dict)

    def test_valid_user(self):
        data = {
            "first_name": "Иван",
            "middle_name": "Иванович",
            "last_name": "Петров",
            "phone": "+79111234567",
            "email": "ivan.petrov@example.com",
            "password": "StrongPass1",
            # "role": self.role.pk,
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()
        self.assertIsInstance(user, User)
        self.assertTrue(user.check_password("StrongPass1"))
        self.assertEqual(user.role.pk, self.role.pk)
