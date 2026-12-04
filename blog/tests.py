from unittest.mock import Mock, patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase, SimpleTestCase
from django.urls import reverse
from django.utils.safestring import SafeString

from blog.models import Post, user_directory_path, Payment
from blog.views import PostListView

User = get_user_model()


# Create your tests here.
class IndexViewTests(TestCase):

    def setUp(self):
        self.user = User(phone="+79876543211", username="user1")
        self.user.set_password("user1")
        self.user.save()

        self.url = reverse("blog:index")
        self.redirect_url = reverse("blog:post-list")

    def test_anonymous_user_index_page_status_and_template(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "index.html")

    def test_authenticated_user_redirected(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.redirect_url)


class PostListViewTests(TestCase):

    def setUp(self):
        self.user = User(phone="+79876543211", username="user1")
        self.user.set_password("user1")
        self.user.save()

        for i in range(1, 8):
            Post.objects.create(
                title=f"Post {i}",
                cover=f"covers/{self.user.id}/{i}.png",
                content=f"Content {i}",
                author=self.user,
                price=i,
            )

        self.url = reverse("blog:post-list")

    def test_post_list_page_status_and_template(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blog/post_list.html")

    def test_pagination(self):
        response = self.client.get(self.url)

        self.assertIn("is_paginated", response.context)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["post_list"]), 4)

        response = self.client.get(self.url + "?page=2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["post_list"]), 3)


class PostListViewUnitTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.user = User(phone="+79876543211", username="user1")
        self.user.set_password("user1")
        self.user.save()

        self.post_old = Post.objects.create(
            title="Old Post",
            cover=f"covers/{self.user.id}/1.png",
            content="Content",
            author=self.user,
            price=0,
            created_at="2026-11-01",
        )
        self.post_new = Post.objects.create(
            title="New Post",
            cover=f"covers/{self.user.id}/2.png",
            content="Content",
            author=self.user,
            price=0,
            created_at="2026-11-15",
        )
        self.url = reverse("blog:post-list")

    def test_queryset_order(self):
        request = self.factory.get(self.url)
        view = PostListView()
        view.setup(request)

        queryset = view.get_queryset()
        self.assertEqual(list(queryset), [self.post_new, self.post_old])


class MyPostListViewTests(TestCase):

    def setUp(self):
        self.user1 = User(phone="+79876543211", username="user1")
        self.user1.set_password("user1")
        self.user1.save()

        self.user2 = User(phone="+79876543212", username="user2")
        self.user2.set_password("user2")
        self.user2.save()

        for i in range(1, 6):
            Post.objects.create(
                title=f"Post {i}",
                cover=f"covers/{self.user1.id}/{i}.png",
                content=f"Content {i}",
                author=self.user1,
                price=i,
            )
            Post.objects.create(
                title=f"Post {i}",
                cover=f"covers/{self.user2.id}/{i}.png",
                content=f"Content {i}",
                author=self.user2,
                price=i,
            )

        self.url = reverse("blog:my-post-list")

    def test_anonymous_user_redirected(self):
        response = self.client.get(self.url)
        expected_redirect_url = f"{reverse(settings.LOGIN_URL)}?next={self.url}"

        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_authenticated_user_template_and_context(self):
        self.client.force_login(self.user1)
        response = self.client.get(self.url)
        user1_posts = Post.objects.filter(author=self.user1).order_by("-created_at")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blog/my_post_list.html")
        self.assertIn("post_list", response.context)
        self.assertQuerySetEqual(response.context["post_list"], user1_posts[:4])

    def test_pagination(self):
        self.client.force_login(self.user1)
        response = self.client.get(self.url)

        self.assertIn("is_paginated", response.context)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["post_list"]), 4)

        response = self.client.get(self.url + "?page=2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["post_list"]), 1)


class MyPostListViewUnitTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.user = User(phone="+79876543211", username="user1")
        self.user.set_password("user1")
        self.user.save()

        self.post_old = Post.objects.create(
            title="Old Post",
            cover=f"covers/{self.user.id}/1.png",
            content="Content",
            author=self.user,
            price=0,
            created_at="2026-11-01",
        )
        self.post_new = Post.objects.create(
            title="New Post",
            cover=f"covers/{self.user.id}/2.png",
            content="Content",
            author=self.user,
            price=0,
            created_at="2026-11-15",
        )
        self.url = reverse("blog:my-post-list")

    def test_queryset_order(self):
        request = self.factory.get(self.url)
        view = PostListView()
        view.setup(request)

        queryset = view.get_queryset()
        self.assertEqual(list(queryset), [self.post_new, self.post_old])


class PostMethodsTests(SimpleTestCase):

    def test_markdown(self):
        ms_text = (
            "# Title\n\n"
            "**Bold**\n\n"
            "```\ncode block\n```\n\n"
            "| Col1 | Col2 |\n"
            "| ---- | ---- |\n"
            "| Val1 | Val2 |"
        )

        post = Post(content=ms_text)
        result = post.rendered_content()

        self.assertIsInstance(result, SafeString)
        self.assertIn("<h1>Title</h1>", result)
        self.assertIn("<strong>Bold</strong>", result)
        self.assertIn("<pre><code>code block\n</code></pre>", result)
        self.assertIn("<table>", result)
        self.assertIn("<th>Col1</th>", result)
        self.assertIn("<td>Val1</td>", result)

    def test_empty_content(self):
        post = Post(content="")
        result = post.rendered_content()
        self.assertEqual(result, "")

    def test_xss_sanitization(self):
        malicious_md = "Safe text <script>alert('xss')</script><img src=x onerror=alert(1)>"
        post = Post(content=malicious_md)
        result = post.rendered_content()

        self.assertNotIn("<script>", result)
        self.assertNotIn("<img>", result)
        self.assertIn("Safe text", result)
        self.assertIn("alert('xss')", result)

    def test_user_directory_path_format(self):
        mock_instance = Mock()
        mock_instance.author.id = 42

        path = user_directory_path(mock_instance, "cover.png")

        self.assertEqual(path, "covers/42/cover.png")


class PostDetailViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user1 = User(phone="+79876543211", username="user1")
        cls.user1.set_password("user1")
        cls.user1.save()

        cls.user2 = User(phone="+79876543212", username="user2")
        cls.user2.set_password("user2")
        cls.user2.save()

        cls.free_post = Post.objects.create(
            title="Test Free Post",
            cover="covers/test_free.png",
            content="#Test  *Free* Post Content",
            author=cls.user1,
            price=0
        )
        cls.paid_post = Post.objects.create(
            title="Test Paid Post",
            cover="covers/test_paid.png",
            content="#Test  *Paid* Post Content",
            author=cls.user1,
            price=0
        )

        cls.url_free_post = reverse("blog:post-detail", kwargs={"pk": cls.free_post.pk})
        cls.url_paid_post = reverse("blog:post-detail", kwargs={"pk": cls.paid_post.pk})

    def test_detail_view_status_and_template(self):
        response = self.client.get(self.url_free_post)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blog/post_detail.html")

    def test_detail_view_context_and_content(self):
        response = self.client.get(self.url_free_post)

        self.assertEqual(response.context["post"], self.free_post)
        self.assertContains(response, self.free_post.title)
        self.assertContains(response, self.free_post.rendered_content())

    def test_detail_view_404_for_nonexisting_post(self):
        bad_url = reverse("blog:post-detail", kwargs={"pk": 999})
        response = self.client.get(bad_url)

        self.assertEqual(response.status_code, 404)
