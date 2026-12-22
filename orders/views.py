import datetime
from decimal import Decimal
import math
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone

from carts.models import Cart, CartItem
from carts.views import _cart_id
from store.models import DRONE_MAX_PAYLOAD_GRAMS
from .forms import OrderForm, DemoPaymentForm
from .models import DELIVERY_CHARGE, Payment, Order, OrderProduct


# How long the drone "flies" on the tracking page after the admin sets the
# order to "Flying". Short so it can be shown in a presentation.
DEMO_FLIGHT_SECONDS = 120

# Demo sandbox accounts for bKash & Nagad (for student project demonstration only)
DEMO_GATEWAY_ACCOUNTS = {
    'bKash': {
        'account_number': '01700000001',
        'otp': '123456',
        'pin': '12345',
        'prefix': 'BKSH',
        'pin_length': 5,
    },
    'Nagad': {
        'account_number': '01800000001',
        'otp': '123456',
        'pin': '1234',
        'prefix': 'NGD',
        'pin_length': 4,
    },
}


# Create your views here.

def _cart_items(request):
    # the cart items of this browser session (same cart as the cart page)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
    except Cart.DoesNotExist:
        return CartItem.objects.none()
    return CartItem.objects.filter(cart=cart, is_active=True)


def _totals(cart_items):
    # same calculation as the cart page: food + 2% VAT + flat drone delivery charge
    total = Decimal('0.00')
    quantity = 0
    for cart_item in cart_items:
        total += (cart_item.product.price * cart_item.quantity)
        quantity += cart_item.quantity
    tax = (2 * total) / 100
    delivery_charge = DELIVERY_CHARGE if quantity > 0 else Decimal('0.00')
    grand_total = total + tax + delivery_charge
    return total, quantity, tax, delivery_charge, grand_total


def _send_order_email(user, order):
    # send the order confirmation email (printed in the terminal in development)
    mail_subject = 'Your SkyBite order #' + order.order_number + ' is placed'
    message = render_to_string('orders/order_received_email.html', {
        'user': user,
        'order': order,
        'order_products': OrderProduct.objects.filter(order=order),
    })
    send_email = EmailMessage(mail_subject, message, to=[order.email])
    send_email.send()


def _weight_info(cart_items):
    # calculate total parcel weight and how many 500 g drone pods are needed
    total_weight = sum(item.product.weight_grams * item.quantity for item in cart_items)
    if total_weight <= 0:
        return 0, 0, 0
    drones_needed = max(1, math.ceil(total_weight / DRONE_MAX_PAYLOAD_GRAMS))
    weight_percent = min(100, int((total_weight * 100) / DRONE_MAX_PAYLOAD_GRAMS))
    return total_weight, drones_needed, weight_percent


@login_required(login_url='login')
def checkout(request, form=None, selected_payment='Cash on delivery'):
    cart_items = _cart_items(request)
    if not cart_items:
        messages.error(request, 'Your order is empty. Add some food first.')
        return redirect('store')

    total, quantity, tax, delivery_charge, grand_total = _totals(cart_items)
    total_weight, drones_needed, weight_percent = _weight_info(cart_items)

    if form is None:
        # fill the form with what we already know about the user
        form = OrderForm(initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'phone': request.user.phone_number,
        })

    context = {
        'form': form,
        'cart_items': cart_items,
        'total': total,
        'quantity': quantity,
        'tax': tax,
        'delivery_charge': delivery_charge,
        'grand_total': grand_total,
        'total_weight': total_weight,
        'max_payload': DRONE_MAX_PAYLOAD_GRAMS,
        'drones_needed': drones_needed,
        'weight_percent': weight_percent,
        'selected_payment': selected_payment,
        'demo_accounts': DEMO_GATEWAY_ACCOUNTS,
    }
    return render(request, 'orders/checkout.html', context)


@login_required(login_url='login')
def place_order(request):
    if request.method != 'POST':
        return redirect('checkout')

    cart_items = _cart_items(request)
    if not cart_items:
        return redirect('store')

    payment_method = request.POST.get('payment_choice', 'Cash on delivery')
    if payment_method not in ('Cash on delivery', 'bKash', 'Nagad'):
        payment_method = 'Cash on delivery'

    form = OrderForm(request.POST)
    if not form.is_valid():
        # show the checkout page again, with the error messages
        return checkout(request, form=form, selected_payment=payment_method)

    # make sure the kitchen has enough of every dish
    for cart_item in cart_items:
        if cart_item.quantity > cart_item.product.stock:
            messages.error(request, f'Sorry, only {cart_item.product.stock} "{cart_item.product.product_name}" left. Please change your order.')
            return redirect('cart')

    total, quantity, tax, delivery_charge, grand_total = _totals(cart_items)

    # save order, copy items, deduct stock, and empty cart atomically
    with transaction.atomic():
        # re-check stock inside transaction before creating order
        for cart_item in cart_items:
            if cart_item.quantity > cart_item.product.stock:
                messages.error(request, f'Sorry, only {cart_item.product.stock} "{cart_item.product.product_name}" left. Please change your order.')
                return redirect('cart')

        order = form.save(commit=False)
        order.user = request.user
        order.order_total = grand_total
        order.tax = tax
        order.delivery_charge = delivery_charge
        order.payment_method = payment_method
        order.ip = request.META.get('REMOTE_ADDR', '')
        order.save()

        # order number = today's date + order id, for example 20261220 + 7 = 202612207
        order.order_number = datetime.date.today().strftime('%Y%m%d') + str(order.id)
        order.save()

        # copy every cart item into the order and reduce the stock
        for cart_item in cart_items:
            order_product = OrderProduct.objects.create(
                order=order,
                user=request.user,
                product=cart_item.product,
                quantity=cart_item.quantity,
                product_price=cart_item.product.price,
            )
            order_product.variations.set(cart_item.variation.all())

            product = cart_item.product
            product.stock -= cart_item.quantity
            product.save()

        # empty the cart
        cart_items.delete()

    # mobile wallet choices go through the demo bKash / Nagad payment page first
    if payment_method in DEMO_GATEWAY_ACCOUNTS:
        return redirect('demo_payment', order_number=order.order_number)

    _send_order_email(request.user, order)
    return redirect('order_complete', order_number=order.order_number)


@login_required(login_url='login')
def demo_payment(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_products = OrderProduct.objects.filter(order=order)

    # already paid or Cash on delivery -> go straight to confirmation
    if order.is_paid or order.payment_method not in DEMO_GATEWAY_ACCOUNTS:
        return redirect('order_complete', order_number=order.order_number)

    if order.status == 'Cancelled':
        messages.error(request, 'This order has been cancelled.')
        return redirect('order_detail', order_number=order.order_number)

    gateway = DEMO_GATEWAY_ACCOUNTS[order.payment_method]

    if request.method == 'POST':
        action = request.POST.get('action', 'confirm')

        # let the customer switch back to Cash on delivery if they change their mind
        if action == 'switch_cod':
            order.payment_method = 'Cash on delivery'
            order.is_paid = False
            order.save()
            _send_order_email(request.user, order)
            messages.success(request, 'Payment method switched to Cash on delivery. Your order is confirmed.')
            return redirect('order_complete', order_number=order.order_number)

        form = DemoPaymentForm(request.POST)
        if form.is_valid():
            wallet_number = form.cleaned_data['wallet_number']
            otp = form.cleaned_data['otp'].strip()
            pin = form.cleaned_data['pin'].strip()

            if otp != gateway['otp']:
                form.add_error('otp', f"Invalid demo OTP. Enter {gateway['otp']} for {order.payment_method} demo.")
            if pin != gateway['pin']:
                form.add_error('pin', f"Invalid demo PIN. Enter {gateway['pin']} for {order.payment_method} demo.")

            if not form.errors:
                # create demo transaction and mark the order paid (never store PIN or OTP)
                with transaction.atomic():
                    txn_id = f"{gateway['prefix']}-{datetime.date.today().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
                    payment = Payment.objects.create(
                        user=request.user,
                        payment_id=txn_id,
                        payment_method=order.payment_method,
                        wallet_number=wallet_number,
                        amount_paid=order.order_total,
                        status='Completed',
                    )
                    order.payment = payment
                    order.is_paid = True
                    order.save()

                _send_order_email(request.user, order)
                messages.success(
                    request,
                    f"Demo {order.payment_method} payment successful! Transaction ID: {payment.payment_id}",
                )
                return redirect('order_complete', order_number=order.order_number)
    else:
        form = DemoPaymentForm(initial={
            'wallet_number': gateway['account_number'],
        })

    context = {
        'order': order,
        'order_products': order_products,
        'form': form,
        'gateway': gateway,
    }
    return render(request, 'orders/demo_payment.html', context)


@login_required(login_url='login')
def order_complete(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_products = OrderProduct.objects.filter(order=order)

    context = {
        'order': order,
        'order_products': order_products,
    }
    return render(request, 'orders/order_complete.html', context)


def _flying_seconds(order):
    # seconds since the drone took off (0 if it has not taken off yet)
    if order.flying_at is None:
        return 0
    return int((timezone.now() - order.flying_at).total_seconds())


@login_required(login_url='login')
def track_order(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_products = OrderProduct.objects.filter(order=order)

    context = {
        'order': order,
        'order_products': order_products,
        'flying_seconds': _flying_seconds(order),
        'flight_seconds': DEMO_FLIGHT_SECONDS,
    }
    return render(request, 'orders/track_order.html', context)


@login_required(login_url='login')
def order_status(request, order_number):
    # small JSON answer for the tracking page, it asks every few seconds
    # "did the status change?" so the page can update itself
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return JsonResponse({
        'status': order.status,
        'flying_seconds': _flying_seconds(order),
    })


@login_required(login_url='login')
def cancel_order(request, order_number):
    # allow the customer to cancel while the order is still New or Preparing
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if request.method != 'POST':
        return redirect('order_detail', order_number=order.order_number)

    if order.status not in ('New', 'Preparing'):
        messages.error(request, f'Order #{order.order_number} cannot be cancelled now (status: {order.get_status_display()}).')
        return redirect('order_detail', order_number=order.order_number)

    with transaction.atomic():
        # restore stock for every dish in the cancelled order
        order_products = OrderProduct.objects.select_related('product').filter(order=order)
        for item in order_products:
            product = item.product
            product.stock += item.quantity
            product.save()

        order.status = 'Cancelled'
        order.save()

        if order.payment and order.is_paid:
            order.payment.status = 'Refund Pending (Demo)'
            order.payment.save()

    messages.success(request, f'Order #{order.order_number} has been cancelled and stock has been restored.')
    return redirect('order_detail', order_number=order.order_number)
