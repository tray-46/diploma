import os
from typing import Any

from django.db.models import QuerySet
from django.http import HttpResponse, HttpRequest, HttpResponseBase
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView, DetailView, ListView
from django.views.generic.edit import CreateView, DeleteView, FormView, UpdateView

from django.shortcuts import redirect
from blog.forms import PostForm
from blog.models import Post, Payment

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


# Create your views here.
class IndexView(TemplateView):
    template_name = "index.html"

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if request.user.is_authenticated:
            return redirect("blog:post-list")
        return super().dispatch(request, *args, **kwargs)


class PostListView(ListView):
    model = Post
    paginate_by = 4

    def get_queryset(self) -> QuerySet[Post]:
        return Post.objects.all().order_by("-created_at")


class PostDetailView(DetailView):
    model = Post


class PostCreateView(CreateView):
    model = Post
    form_class = PostForm
    success_url = reverse_lazy("blog:post-list")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page"] = self.request.GET.get("page", 1)
        return context

    def form_valid(self, form: PostForm) -> HttpResponse:
        form.instance.owner = self.request.user
        return super().form_valid(form)


class PostUpdateView(UpdateView):
    model = Post
    form_class = PostForm

    def get_success_url(self) -> str:
        return reverse("blog:post-detail", kwargs={"pk": self.object.pk})


class PostDeleteView(DeleteView):
    model = Post
    success_url = reverse_lazy("blog:post-list")


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
    endpoint_secret = "sk_test_CLI"
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except (ValueError, stripe.error.SignatureVerificationError) as e:
        return HttpResponse({"error": str(e)}, status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        session_id = session.get("id")

        if session_id:
            try:
                Payment.objects.filter(checkout_session=session_id).update(is_success=True)
            except Payment.DoesNotExist:
                pass

    return  HttpResponse(status=200)
