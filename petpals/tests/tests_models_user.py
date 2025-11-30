from django.forms import ValidationError
from django.test import TestCase
from petpals.models.user_model import User, Roles


class UserTestCase(TestCase):
    def setUp(self):
        self.role = Roles.objects.create(title="User", name="Пользователь")

    def test_basic_user(self):
        user = User.objects.create(
            first_name="Иван",
            middle_name="Иванович",
            last_name="Иванов",
            phone="88005553535",
            role=self.role,
            email="ivan@mail.ru",
            password="Qwerty123",
        )

        try:
            user.full_clean()
        except ValidationError as e:
            self.fail(f"Test raised: {e}")

    def test_user_no_middle_name(self):
        user = User.objects.create(
            first_name="Иван",
            last_name="Иванов",
            phone="88005553535",
            role=self.role,
            email="ivan@mail.ru",
            password="Qwerty123",
        )

        try:
            user.full_clean()
        except ValidationError as e:
            self.fail(f"Test raised: {e}")

    def test_user_no_phone(self):
        user = User.objects.create(
            first_name="Иван",
            middle_name="Иванович",
            last_name="Иванов",
            role=self.role,
            email="ivan@mail.ru",
            password="Qwerty123",
        )

        try:
            user.full_clean()
        except ValidationError as e:
            self.fail(f"Test raised: {e}")

    def test_user_no_extra_fields(self):
        user = User.objects.create(
            first_name="Иван",
            last_name="Иванов",
            role=self.role,
            email="ivan@mail.ru",
            password="Qwerty123",
        )

        try:
            user.full_clean()
        except ValidationError as e:
            self.fail(f"Test raised: {e}")

    def test_user_invalid_first_name(self):
        user = User(
            first_name="Анна)",
            last_name="Владимирова",
            role=self.role,
            email="anna@mail.ru",
            password="Qwerty123",
        )

        with self.assertRaises(ValidationError) as context:
            user.full_clean()

        self.assertIn("first_name", context.exception.message_dict)

    def test_user_invalid_middle_name(self):
        user = User(
            first_name="Анна",
            last_name="Владимирова",
            middle_name="_Сергеевна",
            role=self.role,
            email="anna@mail.ru",
            password="Qwerty123",
        )

        with self.assertRaises(ValidationError) as context:
            user.full_clean()

        self.assertIn("middle_name", context.exception.message_dict)

    def test_user_invalid_email(self):
        user = User(
            first_name="Анна",
            last_name="Владимирова",
            role=self.role,
            email="анна@mail.ru",
            password="Qwerty123",
        )

        with self.assertRaises(ValidationError) as context:
            user.full_clean()

        self.assertIn("email", context.exception.message_dict)

    def test_user_invalid_password(self):
        user = User(
            first_name="Анна",
            last_name="Владимирова",
            role=self.role,
            email="anna@mail.ru",
            password="qwerty",
        )

        with self.assertRaises(ValidationError) as context:
            user.full_clean()

        self.assertIn("password", context.exception.message_dict)

    def test_user_invalid_phone(self):
        user = User(
            first_name="Анна",
            last_name="Владимирова",
            role=self.role,
            phone="888",
            email="anna@mail.ru",
            password="Qwerty123",
        )

        with self.assertRaises(ValidationError) as context:
            user.full_clean()

        self.assertIn("phone", context.exception.message_dict)
