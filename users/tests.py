from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


# Create your tests here.
class UserLoginViewTests(TestCase):
    def setUp(self):
        self.phone = "+79876543211"
        self.password = "Password32!"
        self.user = User(phone=self.phone, username="user1")
        self.user.set_password(self.password)
        self.user.save()

        self.login_url = reverse("users:login")
        self.success_login_redirect_url = reverse("blog:post-list")

    def test_login_page(self):
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "users/login.html")

    def test_login_success(self):
        # print(self.client.login(phone=self.phone, password=self.password))
        response = self.client.post(
            self.login_url,
            {"username": self.phone, "password": self.password},
        )

        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertRedirects(response, reverse("blog:post-list"))

    def test_login_invalid_credentials(self):
        response = self.client.post(
            self.login_url,
            {"username": self.phone, "password": "Wrong!Password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["user"].is_authenticated)


class RegisterViewTests(TestCase):
    def setUp(self):
        self.valid_form_data = {
            "phone": "+79876543211",
            "password1": "Password32!",
            "password2": "Password32!",
        }

        self.register_url = reverse("users:register")
        self.success_register_redirect_url = reverse("blog:post-list")

    def test_register_page(self):
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "users/register.html")

    def test_register_success(self):
        response = self.client.post(
            self.register_url,
            self.valid_form_data,
        )

        self.assertRedirects(response, self.success_register_redirect_url)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

        self.assertEqual(User.objects.count(), 1)
        user = User.objects.first()
        self.assertEqual(user.phone, self.valid_form_data["phone"])
        self.assertTrue(user.check_password(self.valid_form_data["password1"]))

    def test_register_passwords_mismatch(self):
        invalid_data = self.valid_form_data.copy()
        invalid_data["password2"] = "OtherPassword#@1"
        response = self.client.post(
            self.register_url,
            invalid_data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 0)
        self.assertFormError(response.context["form"], "password2", "The two password fields didn’t match.")


class UserModelTests(TestCase):
    def test_str_representation(self):
        user = User(phone="+79876543211")

        self.assertEqual(str(user), "+79876543211")
