from decimal import Decimal

from django.db import models
from django.utils import timezone

from accounts.models import Account
from store.models import Product, Variation


# Create your models here.

# Flat drone delivery charge per order (in Taka)
DELIVERY_CHARGE = Decimal('60.00')

# Steps of one drone delivery. The admin changes the status from the admin
# panel, and the customer sees it on the "Track your drone" page.
order_status_choice = (
    ('New', 'Order placed'),
    ('Preparing', 'Kitchen is preparing'),
    ('Packed', 'Packed & loaded on drone'),
    ('Flying', 'Drone is flying to you'),
    ('Delivered', 'Delivered'),
    ('Cancelled', 'Cancelled'),
)

# Where the drone should release the food box
drop_point_choice = (
    ('Rooftop', 'Rooftop'),
    ('Front gate', 'Front gate'),
    ('Balcony', 'Balcony'),
    ('Open yard', 'Open yard'),
)

payment_method_choice = (
    ('Cash on delivery', 'Cash on delivery'),
    ('bKash', 'bKash'),
    ('Nagad', 'Nagad'),
)


class Payment(models.Model):
    # stores each completed demo mobile-wallet payment (bKash / Nagad)
    user = models.ForeignKey(Account, on_delete=models.CASCADE)
    payment_id = models.CharField(max_length=100)           # demo transaction ID (e.g. BKSH-...)
    payment_method = models.CharField(max_length=30)        # bKash or Nagad
    wallet_number = models.CharField(max_length=20, blank=True)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=30, default='Completed')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.payment_id


class Order(models.Model):
    user = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True)
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, blank=True, null=True)
    order_number = models.CharField(max_length=20)

    # delivery details (filled on the checkout page)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=20)
    email = models.EmailField(max_length=100)
    address_line_1 = models.CharField(max_length=100)
    address_line_2 = models.CharField(max_length=100, blank=True)
    area = models.CharField(max_length=50)
    drop_point = models.CharField(max_length=20, choices=drop_point_choice, default='Rooftop')
    order_note = models.CharField(max_length=200, blank=True)

    # money
    order_total = models.DecimalField(max_digits=10, decimal_places=2)   # grand total (food + VAT + delivery)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=DELIVERY_CHARGE)
    payment_method = models.CharField(max_length=30, choices=payment_method_choice, default='Cash on delivery')
    is_paid = models.BooleanField(default=False)

    # drone delivery progress
    status = models.CharField(max_length=20, choices=order_status_choice, default='New')
    flying_at = models.DateTimeField(null=True, blank=True)      # when the drone took off
    delivered_at = models.DateTimeField(null=True, blank=True)

    ip = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def save(self, *args, **kwargs):
        # remember the time when the drone takes off and when it lands,
        # the tracking page uses this to move the drone on the map
        if self.status == 'Flying' and self.flying_at is None:
            self.flying_at = timezone.now()
        if self.status == 'Delivered' and self.delivered_at is None:
            self.delivered_at = timezone.now()
        super(Order, self).save(*args, **kwargs)

    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def full_address(self):
        address = self.address_line_1
        if self.address_line_2:
            address = address + ', ' + self.address_line_2
        return address + ', ' + self.area

    def sub_total(self):
        # price of the food without VAT and drone delivery charge
        return self.order_total - self.tax - self.delivery_charge

    def step(self):
        # number of the current step (0 to 4), used to colour the progress list
        steps = ['New', 'Preparing', 'Packed', 'Flying', 'Delivered']
        if self.status in steps:
            return steps.index(self.status)
        return -1

    def __str__(self):
        return self.order_number


class OrderProduct(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    user = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variations = models.ManyToManyField(Variation, blank=True)
    quantity = models.IntegerField()
    product_price = models.DecimalField(max_digits=10, decimal_places=2)   # price at the time of the order
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def sub_total(self):
        return self.product_price * self.quantity

    def __str__(self):
        return self.product.product_name
