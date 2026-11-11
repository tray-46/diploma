import os
import requests
import stripe

STRIPE_SECRET_KEY = "sk_test_51UBqvSFt3PMC1gEWZIhoHHRZolSHwW8Z6O3hIzc3Z3ZxkxhnpkTCQ9EUTHEVTfTyWYkcZStX5MbAbQlCkL1xefHV009nDYVHLK"
stripe.api_key = STRIPE_SECRET_KEY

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

def create_checkout_session():
    try:
        print("Creating checkout session")
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": "payment for post"
                        },
                        "unit_amount": 1000,
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url="https://localhost:8000/success/",
            cancel_url="https://localhost:8000/cancel/",
        )
    except Exception as e:
        return str(e)

    print(checkout_session)
    return checkout_session.url


if __name__ == "__main__":
    # intent = create_payment_intent(1000)
    # print(intent)
    print(create_checkout_session())