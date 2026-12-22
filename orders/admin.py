from django.contrib import admin

from .models import Payment, Order, OrderProduct


# Register your models here.

class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_id', 'user', 'payment_method', 'wallet_number', 'amount_paid', 'status', 'created_at']
    list_filter = ('payment_method', 'status')
    search_fields = ['payment_id', 'wallet_number', 'user__email']
    readonly_fields = ('payment_id', 'created_at')
    list_per_page = 20


class OrderProductInline(admin.TabularInline):
    model = OrderProduct
    readonly_fields = ('user', 'product', 'quantity', 'product_price')
    extra = 0


class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'full_name', 'phone', 'area', 'drop_point', 'delivery_charge', 'order_total',
                    'payment_method', 'is_paid', 'status', 'created_at']
    list_editable = ('status', 'is_paid')       # change the drone status straight from the list
    list_filter = ('status', 'is_paid', 'payment_method', 'drop_point')
    search_fields = ['order_number', 'first_name', 'last_name', 'phone', 'email']
    readonly_fields = ('order_number', 'payment', 'flying_at', 'delivered_at', 'ip', 'created_at', 'updated_at')
    list_per_page = 20
    inlines = [OrderProductInline]


class OrderProductAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'user', 'quantity', 'product_price', 'created_at']


admin.site.register(Payment, PaymentAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderProduct, OrderProductAdmin)
