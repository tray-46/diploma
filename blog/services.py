import os
import requests
import stripe
from django.contrib.auth import get_user_model
from stripe.checkout import Session

from blog.models import Post

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
stripe.api_key = STRIPE_SECRET_KEY

User = get_user_model()

def create_payment_intent(amount_cents: int, currency: str = "usd"):
    url = "https://api.stripe.com/v1/payment_intents"

    headers = {
        "Authorization": f"Bearer {STRIPE_SECRET_KEY}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {
        "amount": str(amount_cents),
        "currency": currency,
        "payment_method_types[]": "card",
        "description": "Python Stripe Payment Intent Example",
    }

    response = requests.post(url, headers=headers, data=data, timeout=15)

    if response.status_code != 200:
        print("Stripe error:", response.status_code, response.text)
        raise SystemExit("Failed to create payment intent")

    payment_intent = response.json()
    print("Created Payment Intent:", payment_intent["id"], "status:", payment_intent["status"])
    return payment_intent

def create_checkout_session(user_id: int, post: Post, post_url: str) -> Session:
    try:
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": "payment for post"
                        },
                        "unit_amount": int(post.price * 100),
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=f"{post_url}?payment=success",
            cancel_url=f"{post_url}?payment=canceled",
            metadata={
                "user_id": user_id,
                "post_id": post.id,
            }
        )
    except stripe.error.StripeError as e:
        print(e)
        raise e
    return checkout_session


if __name__ == "__main__":
    # intent = create_payment_intent(1000)
    # print(intent)
    print(create_checkout_session())