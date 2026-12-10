from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

PASSWORD = "Passw0rd!2026"


class BlogPostModelTests(TestCase):
    """模型层：显示名与默认排序。"""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password=PASSWORD)
        cls.old_post = BlogPost.objects.create(title="旧博文", text="旧内容", owner=cls.user)
        cls.new_post = BlogPost.objects.create(title="新博文", text="新内容", owner=cls.user)
        # 把“旧博文”的发表时间往前挪一天，让排序有确定的先后。
        BlogPost.objects.filter(pk=cls.old_post.pk).update(
            date_added=timezone.now() - timedelta(days=1)
        )

    def test_str_returns_title(self):
        self.assertEqual(str(self.old_post), "旧博文")

    def test_default_ordering_puts_newest_first(self):
        self.assertEqual(
            list(BlogPost.objects.values_list("title", flat=True)),
            ["新博文", "旧博文"],
        )


class PublicPageTests(TestCase):
    """19-5：所有博文公开可读，未登录也能看首页。"""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password=PASSWORD)
        cls.post = BlogPost.objects.create(title="公开博文", text="谁都能看", owner=cls.user)

    def test_home_page_is_public(self):
        response = self.client.get(reverse("blogs:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "公开博文")
        self.assertContains(response, "alice")

    def test_home_page_shows_author_name(self):
        response = self.client.get(reverse("blogs:index"))
        self.assertContains(response, "alice")

    def test_edit_link_is_not_shown_to_visitors(self):
        response = self.client.get(reverse("blogs:index"))
        self.assertNotContains(response, reverse("blogs:edit_post", args=[self.post.id]))


class CreatePostTests(TestCase):
    """19-5：只有登录用户能发表，作者自动记为当前用户。"""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password=PASSWORD)

    def test_anonymous_is_redirected_to_login(self):
        url = reverse("blogs:new_post")
        response = self.client.get(url)
        self.assertRedirects(
            response, f"{reverse('accounts:login')}?next={url}", fetch_redirect_response=False
        )

    def test_logged_in_user_can_open_form(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.get(reverse("blogs:new_post"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "写博文")

    def test_creating_post_sets_owner_to_current_user(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.post(
            reverse("blogs:new_post"),
            {"title": "我的新博文", "text": "正文内容"},
        )
        self.assertRedirects(response, reverse("blogs:index"))
        post = BlogPost.objects.get(title="我的新博文")
        self.assertEqual(post.owner, self.user)
        self.assertContains(
            self.client.get(reverse("blogs:index")), "我的新博文"
        )

    def test_invalid_post_is_not_saved(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.post(reverse("blogs:new_post"), {"title": "", "text": ""})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), 0)
        self.assertFormError(response.context["form"], "title", "这个字段是必填项。")


class EditPostTests(TestCase):
    """19-5：只有作者本人能编辑，且校验发生在处理表单之前。"""

    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user("alice", password=PASSWORD)
        cls.bob = User.objects.create_user("bob", password=PASSWORD)
        cls.post = BlogPost.objects.create(
            title="Alice 的博文", text="原始内容", owner=cls.alice
        )
        cls.url = reverse("blogs:edit_post", args=[cls.post.id])

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f"{reverse('accounts:login')}?next={self.url}", fetch_redirect_response=False
        )

    def test_owner_can_edit_post(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "原始内容")

        response = self.client.post(
            self.url, {"title": "Alice 的博文", "text": "修改后的内容"}
        )
        self.assertRedirects(response, reverse("blogs:index"))
        self.post.refresh_from_db()
        self.assertEqual(self.post.text, "修改后的内容")

    def test_non_owner_gets_404_and_post_is_unchanged(self):
        self.client.login(username="bob", password=PASSWORD)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)

        response = self.client.post(
            self.url, {"title": "被篡改的标题", "text": "被篡改的内容"}
        )
        self.assertEqual(response.status_code, 404)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Alice 的博文")
        self.assertEqual(self.post.text, "原始内容")

    def test_missing_post_returns_404(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.get(reverse("blogs:edit_post", args=[9999]))
        self.assertEqual(response.status_code, 404)
