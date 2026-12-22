from django.shortcuts import render, get_object_or_404

from carts.models import CartItem
from category.models import Category
from store.models import Product
from carts.views import _cart_id
from django.core.paginator import EmptyPage,PageNotAnInteger,Paginator

# search + reviews
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect
from orders.models import OrderProduct
from store.forms import ReviewForm
from store.models import ReviewRating


def _sort_products(queryset, sort_key):
    # apply menu sorting option chosen by the customer
    if sort_key == 'price_asc':
        return queryset.order_by('price', '-id')
    if sort_key == 'price_desc':
        return queryset.order_by('-price', '-id')
    if sort_key == 'name':
        return queryset.order_by('product_name')
    return queryset.order_by('-id')


def store(request, category_slug=None):
    sort = request.GET.get('sort', 'newest')
    if category_slug is not None:
        category = get_object_or_404(Category, slug=category_slug)
        products = _sort_products(Product.objects.filter(category=category, is_available=True), sort)
        paginator = Paginator(products, 9)
        page = request.GET.get('page')
        page_products = paginator.get_page(page)
    else:
        products = _sort_products(Product.objects.filter(is_available=True), sort)
        paginator = Paginator(products, 9)
        page = request.GET.get('page')
        page_products = paginator.get_page(page)

    product_count = products.count()

    context = {
        'products': page_products,
        'product_count': product_count,
        'current_sort': sort,
    }
    return render(request, 'store/store.html', context)



def product_detail(request, category_slug, product_slug):
    single_product = get_object_or_404(Product, category__slug=category_slug, slug=product_slug)
    in_cart = CartItem.objects.filter(cart__cart_id=_cart_id(request), product=single_product).exists()
    context = {
        'single_product': single_product,
        'in_cart': in_cart,
    }
    return render(request, 'store/product_detail.html', context)



def search(request):
    products = []        # empty result when there is no keyword (before, this case crashed the page)
    product_count = 0
    keyword = ''
    sort = request.GET.get('sort', 'newest')
    if 'keyword' in request.GET:
        keyword = request.GET['keyword']
        if keyword:
            # search in the dish name and in the description
            qs = Product.objects.filter(is_available=True).filter(Q(description__icontains=keyword) | Q(product_name__icontains=keyword))
            products = _sort_products(qs, sort)
            product_count = products.count()

    context={
        'products': products,
        'product_count': product_count,
        'current_sort': sort,
        'keyword': keyword,
    }
    return render(request, 'store/store.html', context)



@login_required(login_url='login')
def submit_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        # only customers who ordered this dish can review it
        if not OrderProduct.objects.filter(user=request.user, product=product).exists():
            messages.error(request, 'Only customers who ordered this dish can write a review.')
            return redirect(product.get_url())

        try:
            # the user already reviewed this dish -> update the old review
            review = ReviewRating.objects.get(user=request.user, product=product)
            form = ReviewForm(request.POST, instance=review)
            message = 'Thank you! Your review has been updated.'
        except ReviewRating.DoesNotExist:
            form = ReviewForm(request.POST)
            message = 'Thank you! Your review has been submitted.'

        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.ip = request.META.get('REMOTE_ADDR', '')
            review.save()
            messages.success(request, message)
        else:
            messages.error(request, 'Please choose a star rating.')
    return redirect(product.get_url())