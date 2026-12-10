from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RegisterTests(TestCase):
    """注册：表单可访问、创建用户后自动登录。"""

    def test_register_page_renders(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "注册")

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newbie",
                "password1": "A-very-good-pass-2026",
                "password2": "A-very-good-pass-2026",
            },
        )
        self.assertRedirects(response, reverse("blogs:index"))
        self.assertTrue(User.objects.filter(username="newbie").exists())
        # 注册后自动登录：访问首页应能看到“你好，newbie”与“写博文”入口。
        home = self.client.get(reverse("blogs:index"))
        self.assertContains(home, "newbie")

    def test_password_mismatch_does_not_create_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newbie",
                "password1": "A-very-good-pass-2026",
                "password2": "different-pass-2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newbie").exists())


class LoginLogoutTests(TestCase):
    """登录 / 退出：使用 Django 内置认证视图。"""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password="Passw0rd!2026")

    def test_login_page_renders(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_login_with_valid_credentials_redirects_home(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "alice", "password": "Passw0rd!2026"},
        )
        self.assertRedirects(response, reverse("blogs:index"))

    def test_login_with_wrong_password_shows_error(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "alice", "password": "wrong-password"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)

    def test_logout_requires_post(self):
        self.client.login(username="alice", password="Passw0rd!2026")
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("blogs:index"))
