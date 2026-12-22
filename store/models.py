from django.db import models
from django.db.models import Avg, Count
from django.urls import reverse

from accounts.models import Account
from category.models import Category


# Maximum safe parcel weight for one F450 quadcopter flight (in grams)
DRONE_MAX_PAYLOAD_GRAMS = 500


def _stars(value):
    # turn a rating like 3.5 into ['full', 'full', 'full', 'half', 'empty']
    # so the template can draw 5 star icons
    stars = []
    for i in range(1, 6):
        if value >= i:
            stars.append('full')
        elif value >= i - 0.5:
            stars.append('half')
        else:
            stars.append('empty')
    return stars


# Create your models here.

class Product(models.Model):
    product_name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(max_length=500,blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    weight_grams = models.PositiveIntegerField(default=250)     # parcel weight for 500 g drone payload check
    image = models.ImageField(upload_to='photos/products/%Y/%m/%d')
    stock = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def get_url(self):
        return reverse('product_detail', args=[self.category.slug, self.slug])

    def __str__(self):
        return self.product_name

    # ----- reviews and ratings -----
    def averageReview(self):
        reviews = ReviewRating.objects.filter(product=self, status=True).aggregate(average=Avg('rating'))
        avg = 0
        if reviews['average'] is not None:
            avg = round(float(reviews['average']), 1)
        return avg

    def countReview(self):
        reviews = ReviewRating.objects.filter(product=self, status=True).aggregate(count=Count('id'))
        return reviews['count']

    def get_reviews(self):
        return ReviewRating.objects.filter(product=self, status=True).order_by('-updated_at')

    def stars(self):
        return _stars(self.averageReview())


class VariationManager(models.Manager):
    def colors(self):
        return super(VariationManager, self).filter(variation_category='color', is_active=True)

    def sizes(self):
        return super(VariationManager, self).filter(variation_category='size', is_active=True)

variation_category_choice = (
    ('color', 'color'),
    ('size', 'size'),
)

class Variation(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variation_category=models.CharField(max_length=200, choices=variation_category_choice)
    variation_value= models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = VariationManager()


    def __str__(self):
        return self.variation_value


class ReviewRating(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    user = models.ForeignKey(Account, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100, blank=True)
    review = models.TextField(max_length=500, blank=True)
    rating = models.FloatField()
    ip = models.CharField(max_length=50, blank=True)
    status = models.BooleanField(default=True)      # admin can hide a review
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def stars(self):
        return _stars(self.rating)

    def __str__(self):
        return self.subject or f'{self.rating} stars'


