from decimal import Decimal
from typing import Any

from django import forms

from blog.models import Post


class PostForm(forms.ModelForm):
    """
    Form for Post model
    """

    class Meta:
        model = Post
        fields = [
            "title",
            "cover",
            "content",
            "price",
        ]

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})
        self.fields["content"].widget.attrs.update({"class": "markdown-editor"})

    def clean_price(self) -> Decimal:
        price: Decimal = self.cleaned_data["price"]
        if price and not 0.50 < price < 1000000:
            raise forms.ValidationError("Price cannot be less than 0")
        return price
