import json
import uuid
import requests
import hmac
import hashlib
from django.db import transaction
from django.views.decorators.http import require_POST
from .models import Order, OrderItem
from django.shortcuts import render
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


def home(request):
    return render(request, 'store/index.html')

from django.http import JsonResponse
from .models import Product

def product_list(request):
    products = Product.objects.all()
    data = [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "description": p.description,
            "in_stock": p.in_stock,
            "image": p.image.url if p.image else "",
            "stock": p.stock,
        }
        for p in products
    ]
    return JsonResponse(data, safe=False)

# Create your views here.
@require_POST
@login_required(login_url="/signup/")
def checkout_page(request):
    return render(request, "store/checkout.html")

def create_order(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid data"}, status=400)

    name = str(data.get("customer_name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    address = str(data.get("address", "")).strip()
    email = str(data.get("email", "")).strip()
    items = data.get("items", [])

    if not name or not phone or not address or not email or not items:
        return JsonResponse({"error": "please fill in all details and add items."}, status=400)

    clean_items = []
    for entry in items:
        try:
            product = Product.objects.get(id=entry["id"])
            quantity = int(entry['quantity'])
        except (Product.DoesNotExist, KeyError, ValueError, TypeError):
            return JsonResponse({"error": "Invalid item in cart."}, status=400)

        if not product.in_stock:
            return JsonResponse({"error": f"{product.name}" "is out of stock."}, status=400)
        if quantity < 1:
            return JsonResponse({"error": f"Invalid quantity for {product.name}."}, status=400)
        if quantity > product.stock:
            return JsonResponse({"error": f"only {product.stock} of {product.name} left"}, status=400)
        clean_items.append((product, quantity))
        
    with transaction.atomic():
        order = Order.objects.create(customer_name=name, phone=phone, email=email, address=address, user=request.user if request.user.is_authenticated else None,)
        total = 0
        for product, quantity in clean_items:
            OrderItem.objects.create(order=order, product=product, quantity=quantity, price=product.price)
            total += product.price * quantity
            order.total = total
            order.save()
        order.reference = f"KOBO-{order.id}-{uuid.uuid4().hex[:8]}"
        order.save()

        if not settings.PAYSTACK_SECRET_KEY:
            return JsonResponse({"error": "Payments are not set up on the server."}, status=500)

        try:
            response = requests.post(
                "https://api.paystack.co/transaction/initialize",
                headers={"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"},
                json={
                    "email": order.email,
                    "amount": order.total * 100, 
                    "reference": order.reference,
                    "callback_url": request.build_absolute_uri("/payment/verify/"),
                },
                timeout=20,
            )
            payment = response.json()
        except (request.RequestException, ValueError):
            return JsonResponse({"error": "Could not reach the payment provider. please try again."}, status=502)

        if not payment.get("status"):
            return JsonResponse({"error": "Could not start the payment."}, status=502)

        return JsonResponse({
            "order_id": order.id,
            "total": total,
            "payment_url": payment["data"]["authorization_url"],
        }, status=201)

def verify_payment(request):
    reference = request.GET.get("reference", "")
    order = Order.objects.filter(reference=reference).first()
    if order is None:
        return render(request, "store/payment_result.html",
                      {"ok": False, "message": "We could not find that order."}, status=404)

    if order.status == "pending":
        try:
            response = requests.get(
                f"https://api.paystack.co/transaction/verify/{reference}",
                headers={"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"},
                timeout=20,
            )
            result = response.json()
        except (requests.RequestException, ValueError):
            return render(request, "store/payment_result.html",
                          {"ok": False, "message": "We could not confirm your payment right now. Please contact us with your order number."},
                          status=502)

        data = result.get("data") or {}
        paid_ok = (
            result.get("status") is True
            and data.get("status") == "success"
            and data.get("amount") == order.total * 100
        )
        if paid_ok:
            mark_order_paid(order)
            order.refresh_from_db()

    if order.status in PAID_STATES:
        return render(request, "store/payment_result.html",
                      {"ok": True, "message": f"Payment received. Your order {order.id} is confirmed."})
    return render(request, "store/payment_result.html",
                  {"ok": False, "message": "Payment was not completed. Your order has not been paid."})
    
def signup(request):
    next_url = request.GET.get("next", "")
    if request.method == "POST":
      form = UserCreationForm(request.POST)
      if form.is_valid():
          user = form.save()
          login(request, user)
          if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
             return redirect(next_url)
          return redirect("/shop/")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form, "next": next_url})

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "store/my_orders.html", {"orders": orders})

def cart_page(request):
    return render(request, "store/cart.html")

def checkout_page(request):
    return render(request, "store/checkout.html")

def home(request):
    return render(request, "store/landing.html")

def shop(request):
    return render(request, "store/index.html")
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    similar = Product.objects.filter(category=product.category).exclude(pk=pk)[:4]
    product_data = {
        "id": product.id,
        "name": product.name,
        "price": product.price,
        "image": product.image.url if product.image else "",
        "stock": product.stock,
    }
    return render(request, "store/product.html",
                  {"product": product, "similar": similar, "product_data": product_data})

TRACK_STEPS = [
    ("pending", "Order placed"),
    ("paid", "Payment confirmed"),
    ("processing", "Processing"),
    ("shipped", "Shipped"),
    ("delivered", "Delivered"),
]


@login_required
def track_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    keys = [k for k, _ in TRACK_STEPS]
    current = keys.index(order.status) if order.status in keys else 0
    steps = [
        {"label": label, "done": i <= current, "current": i == current}
        for i, (_, label) in enumerate(TRACK_STEPS)
    ]
    return render(request, "store/track.html",
                  {"order": order, "steps": steps, "cancelled": order.status == "cancelled"})

PAID_STATES = {"paid", "processing", "shipped", "delivered"}

def mark_order_paid(order):
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status != "pending":
            return
        order.status = "paid"
        order.save()
        for item in order.items.select_related("product"):
            product = item.product
            product.stock = max(0, product.stock - item.quantity)
            product.save()

@csrf_exempt
@require_POST
def paystack_webhook(request):
    secret = settings.PAYSTACK_SECRET_KEY
    signature = request.headers.get("x-paystack-signature", "")
    expected = hmac.new(secret.encode(), request.body, hashlib.sha512).hexdigest()
    if not secret or not hmac.compare_digest(signature, expected):
        return HttpResponse(status=401)

    try:
        event = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponse(status=400)

    if event.get("event") == "charge.success":
        data = event.get("data") or {}
        order = Order.objects.filter(reference=data.get("reference")).first()
        if order and data.get("status") == "success" and data.get("amount") == order.total * 100:
            mark_order_paid(order)

    return HttpResponse(status=200)