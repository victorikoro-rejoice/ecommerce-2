from django.contrib import messages
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from productsystem.models import Product

from .models import SavedItem


def _redirect_after_action(request):
    next_url = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect('product_list')


@login_required
@require_POST
def save_item(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    _, created = SavedItem.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f'{product.name} added to your saved items.')
    else:
        messages.info(request, f'{product.name} is already in your saved items.')
    return _redirect_after_action(request)


@login_required
@require_POST
def remove_saved_item(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    deleted, _ = SavedItem.objects.filter(user=request.user, product=product).delete()
    if deleted:
        messages.success(request, f'{product.name} removed from your saved items.')
    return _redirect_after_action(request)


@login_required
def saved_items_view(request):
    saved_items = request.user.saved_items.select_related('product')
    cart = request.session.get('cart', {})
    return render(request, 'savedItem/saved_item.html', {
        'saved_items': saved_items,
        'cart_count': sum(cart.values()),
    })
