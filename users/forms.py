from typing import Any

from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserChangeForm as DefaultUserCreationForm
from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    """Form for user registration"""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update(
                {
                    "class": "form-control",
                }
            )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("phone",)


class UserChangeForm(DefaultUserCreationForm):
    """Form for user account change"""

    class Meta(DefaultUserCreationForm.Meta):
        model = User


class LoginForm(AuthenticationForm):
    """Form for user login"""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["password"].label = "Пароль"
        for field in self.fields.values():
            field.widget.attrs.update(
                {
                    "class": "form-control",
                }
            )
