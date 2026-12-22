from decimal import Decimal
import math

from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import render, redirect, get_object_or_404

from carts.models import Cart, CartItem
from orders.models import DELIVERY_CHARGE
from store.models import DRONE_MAX_PAYLOAD_GRAMS, Product, Variation


# Create your views here.
def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        request.session.create()
        cart = request.session.session_key
    return cart


def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id)    # get the product
    if not product.is_available or product.stock <= 0:
        messages.error(request, 'Sorry, this dish is currently sold out.')
        return redirect(product.get_url())

    product_variation = []
    if request.method == "POST":
        for key, value in request.POST.items():
            try:
                variation = Variation.objects.get(
                    product=product,
                    variation_category__iexact=key,
                    variation_value__iexact=value,
                )
                product_variation.append(variation)
            except Variation.DoesNotExist:
                pass

    cart_id = _cart_id(request)
    try:
        cart = Cart.objects.get(cart_id=cart_id)    # get the cart using the cart_id present in the session
    except Cart.DoesNotExist:
        cart = Cart.objects.create(cart_id=cart_id)

    current_var_ids = set(v.id for v in product_variation)
    is_cart_item_exits = CartItem.objects.filter(product=product, cart=cart).exists()
    if is_cart_item_exits:
        cart_item = CartItem.objects.filter(product=product, cart=cart)
        ex_var_list = []
        id_list = []
        for item in cart_item:
            existing_variation_ids = set(v.id for v in item.variation.all())
            ex_var_list.append(existing_variation_ids)
            id_list.append(item.id)

        if current_var_ids in ex_var_list:
            # increase the cart item quantity (guarded by available stock)
            idx = ex_var_list.index(current_var_ids)
            item_id = id_list[idx]
            item = CartItem.objects.get(product=product, id=item_id)
            if item.quantity + 1 > product.stock:
                messages.error(request, f'Sorry, only {product.stock} "{product.product_name}" available right now.')
                return redirect('cart')
            item.quantity += 1
            item.save()
        else:
            item = CartItem.objects.create(product=product, cart=cart, quantity=1)
            if product_variation:
                item.variation.add(*product_variation)
    else:
        cart_item = CartItem.objects.create(
            product=product,
            quantity=1,
            cart=cart,
        )
        if product_variation:
            cart_item.variation.clear()
            cart_item.variation.add(*product_variation)
        cart_item.save()

    return redirect('cart')


def remove_cart(request, product_id, cart_item_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_item = CartItem.objects.get(product=product, cart=cart, id=cart_item_id)
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    except (Cart.DoesNotExist, CartItem.DoesNotExist):
        pass
    return redirect('cart')


def remove_cart_item(request, cart_id, cart_item_id):
    product = get_object_or_404(Product, id=cart_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_item = CartItem.objects.get(product=product, cart=cart, id=cart_item_id)
        cart_item.delete()
    except (Cart.DoesNotExist, CartItem.DoesNotExist):
        pass
    return redirect('cart')


def cart(request, total=0, quantity=0, cart_items=None):
    tax = Decimal('0.00')
    delivery_charge = Decimal('0.00')
    grand_total = Decimal('0.00')
    total_weight = 0
    drones_needed = 0
    weight_percent = 0
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
            total_weight += (cart_item.product.weight_grams * cart_item.quantity)

        if quantity > 0:
            tax = (2 * total) / 100
            delivery_charge = DELIVERY_CHARGE
            grand_total = total + tax + delivery_charge
            drones_needed = max(1, math.ceil(total_weight / DRONE_MAX_PAYLOAD_GRAMS))
            weight_percent = min(100, int((total_weight * 100) / DRONE_MAX_PAYLOAD_GRAMS))

    except ObjectDoesNotExist:
        pass

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax,
        'delivery_charge': delivery_charge,
        'grand_total': grand_total,
        'total_weight': total_weight,
        'max_payload': DRONE_MAX_PAYLOAD_GRAMS,
        'drones_needed': drones_needed,
        'weight_percent': weight_percent,
    }

    return render(request, 'store/cart.html', context)
