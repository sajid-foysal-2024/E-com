import warnings
from decimal import Decimal

from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from accounts.models import Account
from carts.models import Cart, CartItem
from category.models import Category
from orders.models import DELIVERY_CHARGE, Payment, Order, OrderProduct
from store.models import Product, ReviewRating, Variation

# Minimal 1x1 PNG bytes for isolated test uploads
_TINY_PNG = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00'
    b'\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
)


def _img(name='test.png'):
    return SimpleUploadedFile(name, _TINY_PNG, content_type='image/png')


@override_settings(ALLOWED_HOSTS=['testserver', 'localhost', '127.0.0.1'])
class SkyBiteQATests(TestCase):

    def setUp(self):
        self.cat = Category.objects.create(
            category_name='Biryani',
            slug='biryani',
            description='Rice dishes',
            cat_image=_img('cat.png'),
        )
        self.product = Product.objects.create(
            product_name='Kacchi Biryani',
            slug='kacchi-biryani',
            description='Old Dhaka saffron mutton biryani',
            price=Decimal('380.00'),
            stock=5,
            is_available=True,
            category=self.cat,
            image=_img('kacchi.png'),
        )
        self.sold_out = Product.objects.create(
            product_name='Sold Out Dish',
            slug='sold-out-dish',
            description='No stock',
            price=Decimal('200.00'),
            stock=0,
            is_available=True,
            category=self.cat,
            image=_img('sold.png'),
        )
        self.hidden = Product.objects.create(
            product_name='Hidden Secret Dish',
            slug='hidden-secret-dish',
            description='Unavailable item',
            price=Decimal('150.00'),
            stock=10,
            is_available=False,
            category=self.cat,
            image=_img('hidden.png'),
        )
        self.flavour_spicy = Variation.objects.create(
            product=self.product, variation_category='color', variation_value='Spicy', is_active=True
        )
        self.portion_full = Variation.objects.create(
            product=self.product, variation_category='size', variation_value='Full', is_active=True
        )
        self.user = Account.objects.create_user(
            email='buyer@example.com',
            first_name='Buyer',
            last_name='One',
            username='buyer',
            password='StrongPassword#2026',
        )
        self.user.phone_number = '01700000001'
        self.user.is_active = True
        self.user.save()

        self.other_user = Account.objects.create_user(
            email='other@example.com',
            first_name='Other',
            last_name='User',
            username='otheruser',
            password='StrongPassword#2026',
        )
        self.other_user.phone_number = '01700000002'
        self.other_user.is_active = True
        self.other_user.save()

    # ---------- 1. Public pages & store ----------
    def test_public_pages_load_200_and_seo_meta(self):
        for url in [reverse('home'), reverse('store'), self.product.get_url(), reverse('cart'), reverse('login'), reverse('register'), reverse('forgotPassword')]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, msg=f'{url} returned {resp.status_code}')
        home_html = self.client.get(reverse('home')).content.decode('utf-8')
        self.assertIn('name="description"', home_html)
        self.assertIn('property="og:title"', home_html)
        self.assertNotIn('fa-helicopter', home_html)

    def test_category_pagination_has_no_unordered_warning(self):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            resp = self.client.get(self.cat.get_url())
            self.assertEqual(resp.status_code, 200)
            unordered = [x for x in w if 'UnorderedObjectListWarning' in str(x.message)]
            self.assertEqual(unordered, [])

    def test_invalid_product_detail_returns_404_not_500(self):
        resp = self.client.get('/store/category/biryani/does-not-exist/')
        self.assertEqual(resp.status_code, 404)

    def test_search_matching_empty_and_hides_unavailable(self):
        r_ok = self.client.get(reverse('search') + '?keyword=Kacchi')
        self.assertEqual(r_ok.status_code, 200)
        self.assertContains(r_ok, 'Kacchi Biryani')

        r_empty = self.client.get(reverse('search'))
        self.assertEqual(r_empty.status_code, 200)

        r_hidden = self.client.get(reverse('search') + '?keyword=Hidden')
        self.assertEqual(r_hidden.status_code, 200)
        self.assertNotContains(r_hidden, 'Hidden Secret Dish')

    # ---------- 2. Cart & session ----------
    def test_cart_add_new_session_and_variation_order_dedup(self):
        # Add on a brand-new session (Bug #1 regression)
        resp1 = self.client.post(
            reverse('cart_add', args=[self.product.id]),
            {'color': 'Spicy', 'size': 'Full'},
        )
        self.assertRedirects(resp1, reverse('cart'))
        # Add same variations in opposite key order (Bug #11 regression)
        resp2 = self.client.post(
            reverse('cart_add', args=[self.product.id]),
            {'size': 'Full', 'color': 'Spicy'},
        )
        self.assertRedirects(resp2, reverse('cart'))
        items = CartItem.objects.filter(product=self.product)
        self.assertEqual(items.count(), 1)
        self.assertEqual(items.first().quantity, 2)
        self.assertEqual(str(items.first()), 'Kacchi Biryani')  # Bug #9 regression

    def test_cart_guards_sold_out_and_stock_limit(self):
        r_sold = self.client.post(reverse('cart_add', args=[self.sold_out.id]))
        self.assertRedirects(r_sold, self.sold_out.get_url())
        self.assertEqual(CartItem.objects.count(), 0)

        self.product.stock = 1
        self.product.save()
        self.client.post(reverse('cart_add', args=[self.product.id]))
        self.client.post(reverse('cart_add', args=[self.product.id]))
        self.assertEqual(CartItem.objects.get(product=self.product).quantity, 1)

    def test_remove_cart_stale_ids_do_not_500(self):
        r1 = self.client.get(reverse('remove_cart', args=[self.product.id, 99999]))
        r2 = self.client.get(reverse('remove_cart_item', args=[self.product.id, 99999]))
        self.assertRedirects(r1, reverse('cart'))
        self.assertRedirects(r2, reverse('cart'))

    # ---------- 3. Auth & security ----------
    def test_register_duplicate_username_prefix_and_weak_password(self):
        # Weak password rejected
        r_weak = self.client.post(reverse('register'), {
            'first_name': 'A', 'last_name': 'B',
            'email': 'weak@example.com', 'phone_number': '01711111111',
            'password': '123', 'confirm_password': '123',
        })
        self.assertEqual(r_weak.status_code, 200)
        self.assertFalse(Account.objects.filter(email='weak@example.com').exists())

        # Valid registration with same prefix as existing 'buyer' (Bug #4 regression)
        r_ok = self.client.post(reverse('register'), {
            'first_name': 'Buyer', 'last_name': 'Two',
            'email': 'buyer@otherdomain.com', 'phone_number': '01722222222',
            'password': 'StrongPassword#2026', 'confirm_password': 'StrongPassword#2026',
        })
        self.assertRedirects(r_ok, reverse('register'))
        new_user = Account.objects.get(email='buyer@otherdomain.com')
        self.assertNotEqual(new_user.username, 'buyer')
        self.assertFalse(new_user.is_active)
        self.assertEqual(len(mail.outbox), 1)

        # Activate via token
        uid = urlsafe_base64_encode(force_bytes(new_user.pk))
        token = default_token_generator.make_token(new_user)
        r_act = self.client.get(reverse('activate', args=[uid, token]))
        self.assertRedirects(r_act, reverse('login'))
        new_user.refresh_from_db()
        self.assertTrue(new_user.is_active)

    def test_login_preserves_cart_and_blocks_open_redirect(self):
        # Guest adds item
        self.client.post(reverse('cart_add', args=[self.product.id]))
        # External ?next= must NOT redirect off-site
        r_evil = self.client.post(
            reverse('login') + '?next=https://evil.example.com',
            {'email': 'buyer@example.com', 'password': 'StrongPassword#2026'},
        )
        self.assertRedirects(r_evil, reverse('home'))
        # Cart kept after login
        cart_resp = self.client.get(reverse('cart'))
        self.assertContains(cart_resp, 'Kacchi Biryani')

    def test_missing_post_keys_do_not_500(self):
        self.assertRedirects(self.client.post(reverse('login'), {}), reverse('login'))
        self.assertRedirects(self.client.post(reverse('forgotPassword'), {}), reverse('login'))
        self.client.force_login(self.user)
        self.assertRedirects(self.client.post(reverse('change_password'), {}), reverse('change_password'))

    def test_forgot_and_reset_password_flow(self):
        self.client.post(reverse('forgotPassword'), {'email': 'buyer@example.com'})
        self.assertEqual(len(mail.outbox), 1)
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        r_val = self.client.get(reverse('resetpassword_validate', args=[uid, token]))
        self.assertRedirects(r_val, reverse('resetPassword'))
        r_res = self.client.post(reverse('resetPassword'), {
            'password': 'NewStrongPassword#99',
            'confirm_password': 'NewStrongPassword#99',
        })
        self.assertRedirects(r_res, reverse('login'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStrongPassword#99'))

    def test_account_permissions_restricted_for_regular_users(self):
        self.assertFalse(self.user.has_perm('orders.change_order'))
        self.assertFalse(self.user.has_module_perms('orders'))  # Bug #10 regression
        self.client.force_login(self.user)
        r_admin = self.client.get('/admin/')
        self.assertEqual(r_admin.status_code, 302)

    # ---------- 4. Checkout, Orders, Tracking & IDOR ----------
    def test_full_order_flow_and_idor_protection(self):
        # Empty cart redirects from checkout
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('checkout')), reverse('store'))

        # Add item & place order
        self.client.post(reverse('cart_add', args=[self.product.id]), {'color': 'Spicy', 'size': 'Full'})
        r_place = self.client.post(reverse('place_order'), {
            'first_name': 'Buyer', 'last_name': 'One',
            'phone': '01700000001', 'email': 'buyer@example.com',
            'address_line_1': 'House 12, Road 4', 'address_line_2': '',
            'area': 'Mohammadpur', 'drop_point': 'Rooftop', 'order_note': 'Call on arrival',
        })
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertRedirects(r_place, reverse('order_complete', args=[order.order_number]))
        # food 380 + 2% VAT (7.60) + flat drone delivery charge (60.00) = 447.60
        self.assertEqual(order.delivery_charge, DELIVERY_CHARGE)
        self.assertEqual(order.order_total, Decimal('447.60'))
        self.assertEqual(order.sub_total(), Decimal('380.00'))
        self.assertEqual(order.payment_method, 'Cash on delivery')
        self.assertFalse(order.is_paid)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)
        self.assertEqual(CartItem.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Tk 60.00', mail.outbox[0].body)

        # Owner can track order & poll JSON status
        self.assertEqual(self.client.get(reverse('track_order', args=[order.order_number])).status_code, 200)
        j = self.client.get(reverse('order_status', args=[order.order_number]))
        self.assertEqual(j.status_code, 200)
        self.assertEqual(j.json()['status'], 'New')

        # Other user cannot view owner's order (IDOR check)
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(reverse('order_detail', args=[order.order_number])).status_code, 404)
        self.assertEqual(self.client.get(reverse('order_complete', args=[order.order_number])).status_code, 404)
        self.assertEqual(self.client.get(reverse('demo_payment', args=[order.order_number])).status_code, 404)
        self.assertEqual(self.client.get(reverse('track_order', args=[order.order_number])).status_code, 404)
        self.assertEqual(self.client.get(reverse('order_status', args=[order.order_number])).status_code, 404)

    def test_demo_bkash_payment_and_delivery_charge(self):
        self.client.force_login(self.user)
        self.client.post(reverse('cart_add', args=[self.product.id]), {'color': 'Spicy', 'size': 'Full'})

        # Cart shows delivery charge and grand total
        cart_resp = self.client.get(reverse('cart'))
        self.assertEqual(cart_resp.context['delivery_charge'], DELIVERY_CHARGE)
        self.assertEqual(cart_resp.context['grand_total'], Decimal('447.60'))

        # Checkout with bKash redirects to demo payment gateway
        r_place = self.client.post(reverse('place_order'), {
            'first_name': 'Buyer', 'last_name': 'One',
            'phone': '01700000001', 'email': 'buyer@example.com',
            'address_line_1': 'House 12, Road 4', 'address_line_2': '',
            'area': 'Mohammadpur', 'drop_point': 'Rooftop', 'order_note': '',
            'payment_choice': 'bKash',
        })
        order = Order.objects.first()
        self.assertRedirects(r_place, reverse('demo_payment', args=[order.order_number]))
        self.assertEqual(order.payment_method, 'bKash')
        self.assertFalse(order.is_paid)
        self.assertEqual(len(mail.outbox), 0)

        # Wrong OTP / PIN rejected
        r_bad = self.client.post(reverse('demo_payment', args=[order.order_number]), {
            'action': 'confirm', 'wallet_number': '01700000001', 'otp': '000000', 'pin': '99999',
        })
        self.assertEqual(r_bad.status_code, 200)
        order.refresh_from_db()
        self.assertFalse(order.is_paid)
        self.assertEqual(Payment.objects.count(), 0)

        # Other user cannot submit payment for this order (IDOR)
        self.client.force_login(self.other_user)
        r_idor = self.client.post(reverse('demo_payment', args=[order.order_number]), {
            'action': 'confirm', 'wallet_number': '01700000001', 'otp': '123456', 'pin': '12345',
        })
        self.assertEqual(r_idor.status_code, 404)

        # Owner completes demo bKash payment
        self.client.force_login(self.user)
        r_ok = self.client.post(reverse('demo_payment', args=[order.order_number]), {
            'action': 'confirm', 'wallet_number': '01700000001', 'otp': '123456', 'pin': '12345',
        })
        self.assertRedirects(r_ok, reverse('order_complete', args=[order.order_number]))
        order.refresh_from_db()
        self.assertTrue(order.is_paid)
        self.assertIsNotNone(order.payment)
        self.assertTrue(order.payment.payment_id.startswith('BKSH-'))
        self.assertEqual(order.payment.amount_paid, Decimal('447.60'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(order.payment.payment_id, mail.outbox[0].body)

        # Revisiting payment page after paying redirects to order_complete (no double pay)
        r_again = self.client.get(reverse('demo_payment', args=[order.order_number]))
        self.assertRedirects(r_again, reverse('order_complete', args=[order.order_number]))

    def test_demo_nagad_payment_and_switch_to_cod(self):
        self.client.force_login(self.user)
        # 1) Nagad demo payment succeeds
        self.client.post(reverse('cart_add', args=[self.product.id]))
        self.client.post(reverse('place_order'), {
            'first_name': 'Buyer', 'last_name': 'One',
            'phone': '01800000001', 'email': 'buyer@example.com',
            'address_line_1': 'Road 7', 'address_line_2': '',
            'area': 'Dhanmondi', 'drop_point': 'Balcony', 'order_note': '',
            'payment_choice': 'Nagad',
        })
        nagad_order = Order.objects.order_by('-id').first()
        r_pay = self.client.post(reverse('demo_payment', args=[nagad_order.order_number]), {
            'action': 'confirm', 'wallet_number': '01800000001', 'otp': '123456', 'pin': '1234',
        })
        self.assertRedirects(r_pay, reverse('order_complete', args=[nagad_order.order_number]))
        nagad_order.refresh_from_db()
        self.assertTrue(nagad_order.is_paid)
        self.assertTrue(nagad_order.payment.payment_id.startswith('NGD-'))

        # 2) Switching unpaid Nagad order to Cash on delivery works cleanly
        self.client.post(reverse('cart_add', args=[self.product.id]))
        self.client.post(reverse('place_order'), {
            'first_name': 'Buyer', 'last_name': 'One',
            'phone': '01800000001', 'email': 'buyer@example.com',
            'address_line_1': 'Road 7', 'address_line_2': '',
            'area': 'Dhanmondi', 'drop_point': 'Front gate', 'order_note': '',
            'payment_choice': 'Nagad',
        })
        cod_order = Order.objects.order_by('-id').first()
        r_switch = self.client.post(reverse('demo_payment', args=[cod_order.order_number]), {'action': 'switch_cod'})
        self.assertRedirects(r_switch, reverse('order_complete', args=[cod_order.order_number]))
        cod_order.refresh_from_db()
        self.assertEqual(cod_order.payment_method, 'Cash on delivery')
        self.assertFalse(cod_order.is_paid)

    # ---------- 5. Reviews ----------
    def test_review_buyer_only_and_rating_bounds(self):
        # Non-buyer blocked
        self.client.force_login(self.other_user)
        self.client.post(reverse('submit_review', args=[self.product.id]), {'rating': '5', 'subject': 'Nice', 'review': 'Good'})
        self.assertEqual(ReviewRating.objects.count(), 0)

        # Create order for self.user
        order = Order.objects.create(
            user=self.user, order_number='2026122299', first_name='Buyer', last_name='One',
            phone='01700000001', email='buyer@example.com', address_line_1='H1', area='Dhaka',
            order_total=Decimal('387.60'), tax=Decimal('7.60'),
        )
        OrderProduct.objects.create(
            order=order, user=self.user, product=self.product, quantity=1, product_price=self.product.price
        )
        self.client.force_login(self.user)
        # Out-of-range rating rejected (Bug #8 regression)
        self.client.post(reverse('submit_review', args=[self.product.id]), {'rating': '6', 'subject': 'Hack', 'review': ''})
        self.assertEqual(ReviewRating.objects.count(), 0)

        # Valid review created, second review updates instead of duplicating
        self.client.post(reverse('submit_review', args=[self.product.id]), {'rating': '4', 'subject': 'Good', 'review': 'Hot!'})
        self.assertEqual(ReviewRating.objects.count(), 1)
        self.client.post(reverse('submit_review', args=[self.product.id]), {'rating': '5', 'subject': 'Great', 'review': 'Very hot!'})
        self.assertEqual(ReviewRating.objects.count(), 1)
        self.assertEqual(ReviewRating.objects.first().rating, 5.0)

    # ---------- 6. Dashboard & profile ----------
    def test_dashboard_and_profile_update(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('my_orders')).status_code, 200)
        self.assertEqual(self.client.get(reverse('edit_profile')).status_code, 200)
        r_edit = self.client.post(reverse('edit_profile'), {
            'first_name': 'Updated', 'last_name': 'Name', 'phone_number': '01799999999',
        })
        self.assertRedirects(r_edit, reverse('edit_profile'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')

    # ---------- 7. Store sorting, 500g payload check, cancel & print receipt ----------
    def test_store_sorting_and_drone_payload_meter(self):
        cheap = Product.objects.create(
            product_name='A Budget Snack', slug='a-budget-snack', description='Light snack',
            price=Decimal('120.00'), weight_grams=180, stock=10, is_available=True,
            category=self.cat, image=_img('cheap.png'),
        )
        self.product.weight_grams = 380
        self.product.save()

        # Price low-to-high puts cheap (120) before Kacchi (380)
        r_asc = self.client.get(reverse('store') + '?sort=price_asc')
        self.assertEqual(r_asc.status_code, 200)
        names_asc = [p.slug for p in r_asc.context['products']]
        self.assertLess(names_asc.index('a-budget-snack'), names_asc.index('kacchi-biryani'))

        # Price high-to-low puts Kacchi (380) before cheap (120)
        r_desc = self.client.get(reverse('store') + '?sort=price_desc')
        names_desc = [p.slug for p in r_desc.context['products']]
        self.assertLess(names_desc.index('kacchi-biryani'), names_desc.index('a-budget-snack'))

        # Payload check: 1 x 380 g fits in 1 drone; + 1 x 180 g = 560 g requires 2 drones
        self.client.post(reverse('cart_add', args=[self.product.id]))
        c1 = self.client.get(reverse('cart'))
        self.assertEqual(c1.context['total_weight'], 380)
        self.assertEqual(c1.context['drones_needed'], 1)

        self.client.post(reverse('cart_add', args=[cheap.id]))
        c2 = self.client.get(reverse('cart'))
        self.assertEqual(c2.context['total_weight'], 560)
        self.assertEqual(c2.context['drones_needed'], 2)

    def test_customer_cancel_order_restores_stock_and_blocks_flying(self):
        self.client.force_login(self.user)
        # Place paid bKash order (stock 5 -> 4)
        self.client.post(reverse('cart_add', args=[self.product.id]))
        self.client.post(reverse('place_order'), {
            'first_name': 'Buyer', 'last_name': 'One',
            'phone': '01700000001', 'email': 'buyer@example.com',
            'address_line_1': 'Road 5', 'address_line_2': '',
            'area': 'Mohammadpur', 'drop_point': 'Rooftop', 'order_note': '',
            'payment_choice': 'bKash',
        })
        order = Order.objects.order_by('-id').first()
        self.client.post(reverse('demo_payment', args=[order.order_number]), {
            'action': 'confirm', 'wallet_number': '01700000001', 'otp': '123456', 'pin': '12345',
        })
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)

        # Order detail contains Print receipt and Cancel order controls
        r_det = self.client.get(reverse('order_detail', args=[order.order_number]))
        self.assertContains(r_det, 'Print receipt')
        self.assertContains(r_det, 'Cancel order')

        # Other user cannot cancel (IDOR)
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.post(reverse('cancel_order', args=[order.order_number])).status_code, 404)

        # Owner cancels New order -> Cancelled, stock restored 4 -> 5, payment marked refund pending
        self.client.force_login(self.user)
        r_can = self.client.post(reverse('cancel_order', args=[order.order_number]))
        self.assertRedirects(r_can, reverse('order_detail', args=[order.order_number]))
        order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(order.status, 'Cancelled')
        self.assertEqual(self.product.stock, 5)
        self.assertEqual(order.payment.status, 'Refund Pending (Demo)')

        # Flying order cannot be cancelled
        order.status = 'Flying'
        order.save()
        self.client.post(reverse('cancel_order', args=[order.order_number]))
        order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(order.status, 'Flying')
        self.assertEqual(self.product.stock, 5)
