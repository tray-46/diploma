import bleach
import markdown
from django.contrib.auth import get_user_model
from django.db import models
from django.utils.safestring import mark_safe

User = get_user_model()


# Create your models here.
def user_directory_path(instance, filename):
    """Determine the path of the user directory for posts covers upload"""
    return f"covers/{instance.author.id}/{filename}"


class Post(models.Model):
    """
    Represent a post
    """

    title = models.CharField(max_length=250, verbose_name="Title", help_text="Enter a title for the post")
    cover = models.ImageField(
        upload_to=user_directory_path, verbose_name="Cover", help_text="Upload image for post cover"
    )
    content = models.TextField(verbose_name="Content", help_text="Enter a content of the post")
    author = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="posts",
        verbose_name="Author",
        help_text="Author of the post",
    )
    price = models.DecimalField(
        default=0,
        max_digits=8,
        decimal_places=2,
        verbose_name="Price",
        help_text="Enter a price of access to this post",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated")

    def rendered_content(self):
        html = markdown.markdown(self.content, extensions=["fenced_code", "tables"])
        return mark_safe(
            bleach.clean(
                html,
                tags=set(bleach.sanitizer.ALLOWED_TAGS)
                | set(["p", "h1", "h2", "h3", "pre", "code", "table", "thead", "tbody", "tr", "th", "td"]),
                strip=True,
            )
        )


class Payment(models.Model):
    """
    Represent a payment for a blog post
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="payments", verbose_name="User")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="payments", verbose_name="Post")
    checkout_session = models.CharField(max_length=500, verbose_name="Stripe checkout session id")
    is_success = models.BooleanField(default=False, verbose_name="Indicates whether this payment is successful")
