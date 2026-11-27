from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse

from blog.models import Post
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
