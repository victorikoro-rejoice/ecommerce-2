from decimal import Decimal

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from savedItem.models import SavedItem

from .forms import CheckoutForm, ProductForm, SignUpForm
from .models import Order, OrderItem, Product


class StoreLoginView(LoginView):
    def form_valid(self, form):
        messages.success(self.request, "You are now signed in.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            "We couldn't sign you in. Check your username and password and try again.",
        )
        return super().form_invalid(form)


class StorePasswordResetView(PasswordResetView):
    template_name = "registration/nova_password_reset_form.html"
    email_template_name = "registration/nova_password_reset_email.html"
    subject_template_name = "registration/nova_password_reset_subject.txt"


class StorePasswordResetDoneView(PasswordResetDoneView):
    template_name = "registration/nova_password_reset_done.html"


class StorePasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "registration/nova_password_reset_confirm.html"


class StorePasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "registration/nova_password_reset_complete.html"


def sign_up(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account is ready. You are now signed in.")
            next_url = request.POST.get("next", "")
            if url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("product_list")
    else:
        form = SignUpForm()

    return render(request, "registration/signup.html", {
        "form": form,
        "next": request.GET.get("next", ""),
    })


def product_list(request):
    search_query = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(color__icontains=search_query)
        )
    cart = request.session.get("cart", {})
    saved_product_ids = set()
    if request.user.is_authenticated:
        saved_product_ids = set(
            SavedItem.objects.filter(user=request.user).values_list(
                "product_id",
                flat=True,
            )
        )
    return render(request, "products.html", {
        "products": products,
        "search_query": search_query,
        "cart_count": sum(cart.values()),
        "saved_product_ids": saved_product_ids,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    return render(request, "product_detail.html", {
        "product": product,
        "cart_count": sum(cart.values()),
        "is_saved": request.user.is_authenticated and SavedItem.objects.filter(
            user=request.user,
            product=product,
        ).exists(),
    })


def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, "Product created successfully.")
            return redirect("product_detail", pk=product.pk)
    else:
        form = ProductForm()
    return render(request, "product_form.html", {
        "form": form,
        "title": "Create product",
        "submit_label": "Create product",
    })


def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully.")
            return redirect("product_detail", pk=product.pk)
    else:
        form = ProductForm(instance=product)
    return render(request, "product_form.html", {
        "form": form,
        "product": product,
        "title": "Edit product",
        "submit_label": "Save changes",
    })


def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted successfully.")
        return redirect("product_list")
    return render(request, "product_confirm_delete.html", {"product": product})


@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    product_id = str(product.pk)
    current_quantity = int(cart.get(product_id, 0))

    if current_quantity >= product.quantity:
        messages.warning(request, "No more stock is available for this product.")
    else:
        cart[product_id] = current_quantity + 1
        request.session["cart"] = cart
        messages.success(request, f"{product.name} added to cart.")

    return redirect(request.POST.get("next") or "product_list")


def cart_detail(request):
    cart = request.session.get("cart", {})
    items = []
    total = Decimal("0")

    for product_id, quantity in cart.items():
        product = Product.objects.filter(pk=product_id).first()
        if product:
            quantity = int(quantity)
            subtotal = product.price * quantity
            total += subtotal
            items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
            })

    return render(request, "cart.html", {
        "items": items,
        "total": total,
        "cart_count": sum(int(quantity) for quantity in cart.values()),
    })


class OutOfStockError(Exception):
    pass


@login_required
def checkout(request):
    cart = request.session.get("cart", {})
    items = []
    total = Decimal("0")
    products = {
        str(product.pk): product
        for product in Product.objects.filter(pk__in=cart.keys())
    }

    for product_id, quantity in cart.items():
        product = products.get(str(product_id))
        if product is None:
            continue
        quantity = int(quantity)
        if quantity > 0:
            subtotal = product.price * quantity
            total += subtotal
            items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
            })

    if len(items) != len(cart):
        messages.warning(
            request,
            "Some cart items are no longer available. Review your cart before checkout.",
        )
        return redirect("cart_detail")

    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("cart_detail")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    locked_products = {
                        str(product.pk): product
                        for product in Product.objects.select_for_update().filter(
                            pk__in=[item["product"].pk for item in items]
                        )
                    }
                    current_total = Decimal("0")

                    for item in items:
                        product = locked_products.get(str(item["product"].pk))
                        if product is None or item["quantity"] > product.quantity:
                            raise OutOfStockError
                        current_total += product.price * item["quantity"]

                    for item in items:
                        product = locked_products[str(item["product"].pk)]
                        updated = Product.objects.filter(
                            pk=product.pk,
                            quantity__gte=item["quantity"],
                        ).update(quantity=F("quantity") - item["quantity"])
                        if not updated:
                            raise OutOfStockError

                    order = Order.objects.create(
                        user=request.user,
                        total=current_total,
                        **form.cleaned_data,
                    )
                    OrderItem.objects.bulk_create([
                        OrderItem(
                            order=order,
                            product=locked_products[str(item["product"].pk)],
                            product_name=locked_products[str(item["product"].pk)].name,
                            unit_price=locked_products[str(item["product"].pk)].price,
                            quantity=item["quantity"],
                        )
                        for item in items
                    ])
            except OutOfStockError:
                messages.error(
                    request,
                    "Some items no longer have enough stock. Review your cart and try again.",
                )
                return redirect("cart_detail")

            request.session.pop("cart", None)
            messages.success(request, "Your order has been placed.")
            return redirect("order_detail", pk=order.pk)
    else:
        form = CheckoutForm(initial={
            "full_name": request.user.get_full_name(),
            "email": request.user.email,
        })

    return render(request, "checkout.html", {
        "form": form,
        "items": items,
        "total": total,
        "cart_count": sum(int(quantity) for quantity in cart.values()),
    })


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, "order_history.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        pk=pk,
        user=request.user,
    )
    return render(request, "order_detail.html", {"order": order})


@require_POST
def update_cart(request, pk):
    cart = request.session.get("cart", {})
    product_id = str(pk)
    action = request.POST.get("action")
    product = get_object_or_404(Product, pk=pk)

    if action == "remove":
        cart.pop(product_id, None)
    elif action == "increase":
        if int(cart.get(product_id, 0)) < product.quantity:
            cart[product_id] = int(cart.get(product_id, 0)) + 1
    elif action == "decrease":
        quantity = int(cart.get(product_id, 0)) - 1
        if quantity > 0:
            cart[product_id] = quantity
        else:
            cart.pop(product_id, None)

    request.session["cart"] = cart
    return redirect("cart_detail")
