from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView
from django.contrib.auth import login

from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy

from django.views.generic.edit import CreateView

from .forms import LoginForm, RegisterForm

# Create your views here.
class RegisterView(CreateView):
    template_name = "users/register.html"
    form_class = RegisterForm
    success_url = reverse_lazy("blog:post-list")

    def form_valid(self, form: RegisterForm) -> HttpResponse:
        user = form.save()

        users_groups, _ = Group.objects.get_or_create(name="Users")
        user.groups.add(users_groups)

        login(self.request, user)

        return redirect(self.success_url)


class UserLoginView(LoginView):
    template_name = "users/login.html"
    form_class = LoginForm
