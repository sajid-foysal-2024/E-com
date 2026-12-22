from django.contrib import admin
from .models import Product, Variation, ReviewRating


# Register your models here.

class ProductAdmin(admin.ModelAdmin):
    list_display = ['product_name', 'price', 'weight_grams', 'stock', 'is_available', 'created_at', 'updated_at']
    prepopulated_fields = {'slug': ('product_name',)}
    search_fields = ['product_name']

class VariationAdmin(admin.ModelAdmin):
    list_display = ['product', 'variation_category','is_active', 'created_at']
    list_editable = ('is_active',)
    list_filter = ('product', 'variation_category', 'is_active')

class ReviewRatingAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'subject', 'status', 'created_at']
    list_editable = ('status',)     # untick to hide a review
    list_filter = ('status', 'rating')

admin.site.register(Product, ProductAdmin)
admin.site.register(Variation, VariationAdmin)
admin.site.register(ReviewRating, ReviewRatingAdmin)