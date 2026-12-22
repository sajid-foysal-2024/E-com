

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from django.shortcuts import render, redirect



from accounts.forms import RegisterForm
from accounts.models import Account
from django.contrib import messages, auth

#verify email
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode,urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage

# cart, orders, dashboard
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from accounts.forms import UserForm
from carts.models import Cart
from carts.views import _cart_id
from orders.models import Order, OrderProduct


def _keep_cart(request, old_cart_id):
    # Django gives a new session key when someone logs in (or changes the
    # password). Our cart is saved with the session key, so move the cart
    # from the old key to the new key, otherwise the cart would be empty.
    new_cart_id = _cart_id(request)
    if old_cart_id != new_cart_id:
        Cart.objects.filter(cart_id=old_cart_id).update(cart_id=new_cart_id)




# Create your views here.

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            email = form.cleaned_data['email']
            phone_number = form.cleaned_data['phone_number']
            password = form.cleaned_data['password']
            base_username = email.split('@')[0]
            username = base_username
            suffix = 2
            while Account.objects.filter(username=username).exists():
                username = f'{base_username}{suffix}'
                suffix += 1
            user = Account.objects.create_user(first_name=first_name, last_name=last_name, email=email,
                                               username=username, password=password)
            user.phone_number = phone_number
            user.save()



            #USER Activation
            current_site=get_current_site(request)
            mail_subject = 'Please Activate your account'
            message = render_to_string('accounts/account_activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token':default_token_generator.make_token(user),
            })
            to_email = email
            send_email=EmailMessage(mail_subject, message, to=[to_email])
            send_email.send()
            messages.success(request, 'Thank you for registering with us . we have sent you a verification email to your email address. Please verify it.')
            return redirect('register')

    else:
        form = RegisterForm()
    context = {
        'form': form,
    }
    return render(request, 'accounts/register.html', context)


def login(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        next_url = request.GET.get('next')

        user = auth.authenticate(email=email, password=password)

        if user is not None:
            old_cart_id = _cart_id(request)     # remember the guest cart
            auth.login(request, user)
            _keep_cart(request, old_cart_id)    # and keep it after login

            # go back to the page that asked for login (for example checkout)
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('home')
        else:
            messages.error(request, 'Invalid Credentials')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                from urllib.parse import quote
                return redirect(f"/accounts/login/?next={quote(next_url)}")
            return redirect('login')
    return render(request, 'accounts/login.html')

@login_required(login_url='login')
def logout(request):
    auth.logout(request)
    messages.success(request, 'Logout Successful.')
    return redirect('login')




def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user= Account.objects.get(pk=uid)
    except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
        user = None



    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Congratulations! Your account has been activated. Please sign in.')
        return redirect('login')
    else:
        messages.error(request, 'Invalid Credentials')
        return redirect('register')


# ======================= DASHBOARD =======================

@login_required(login_url='login')
def dashboard(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    # the newest order that is still on its way (to show "Track your drone")
    active_order = orders.exclude(status__in=['Delivered', 'Cancelled']).first()

    context = {
        'orders': orders[:5],
        'orders_count': orders.count(),
        'delivered_count': orders.filter(status='Delivered').count(),
        'active_order': active_order,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
    }
    return render(request, 'accounts/my_orders.html', context)


@login_required(login_url='login')
def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_products = OrderProduct.objects.filter(order=order)
    context = {
        'order': order,
        'order_products': order_products,
    }
    return render(request, 'accounts/order_detail.html', context)


@login_required(login_url='login')
def edit_profile(request):
    if request.method == 'POST':
        form = UserForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('edit_profile')
    else:
        form = UserForm(instance=request.user)
    context = {
        'form': form,
    }
    return render(request, 'accounts/edit_profile.html', context)


@login_required(login_url='login')
def change_password(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        user = request.user

        if not user.check_password(current_password):
            messages.error(request, 'Your current password is wrong.')
            return redirect('change_password')
        if new_password != confirm_password:
            messages.error(request, "New passwords don't match !")
            return redirect('change_password')
        try:
            validate_password(new_password, user)     # Django's password rules
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
            return redirect('change_password')

        old_cart_id = _cart_id(request)
        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)       # stay logged in
        _keep_cart(request, old_cart_id)
        messages.success(request, 'Your password has been changed.')
        return redirect('change_password')
    return render(request, 'accounts/change_password.html')


# ======================= FORGOT PASSWORD =======================

def forgotPassword(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user = Account.objects.filter(email__iexact=email).first()
        if user is not None:
            # same idea as the activation email: a link with uid + token
            current_site = get_current_site(request)
            mail_subject = 'Reset your SkyBite password'
            message = render_to_string('accounts/reset_password_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            send_email = EmailMessage(mail_subject, message, to=[user.email])
            send_email.send()
        # same message in both cases, so nobody can find out which emails are registered
        messages.success(request, 'If this email has an account, we have sent a password reset link to it.')
        return redirect('login')
    return render(request, 'accounts/forgotPassword.html')


def resetpassword_validate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = Account.objects.get(pk=uid)
    except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        request.session['uid'] = uid      # remember who is resetting
        messages.success(request, 'Please choose a new password.')
        return redirect('resetPassword')
    else:
        messages.error(request, 'This reset link is invalid or has expired.')
        return redirect('forgotPassword')


def resetPassword(request):
    uid = request.session.get('uid')
    if uid is None:
        return redirect('forgotPassword')

    if request.method == 'POST':
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        user = Account.objects.filter(pk=uid).first()
        if user is None:
            del request.session['uid']
            messages.error(request, 'This reset link is invalid or has expired.')
            return redirect('forgotPassword')

        if password != confirm_password:
            messages.error(request, "Passwords don't match !")
            return redirect('resetPassword')
        try:
            validate_password(password, user)
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
            return redirect('resetPassword')

        user.set_password(password)
        user.save()
        del request.session['uid']
        messages.success(request, 'Password reset successful. Please log in.')
        return redirect('login')
    return render(request, 'accounts/resetPassword.html')



