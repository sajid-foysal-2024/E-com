# Project context: SkyBite (Django drone food delivery website)

## About the project
- SkyBite is the web platform of our final year CSE project "Autonomous Drone Delivery System" (CSE-4114, Group 02, ShEC). Users order food online and a quadcopter delivers it. Built with Django by Md Sajid Foysal.
- The code started as the GreatKart e-commerce tutorial, so the Django project package is still named `greatkart` and the apps are still `store` / `carts` / `category` / `accounts`. Only the design (templates + static) was changed to SkyBite. Do not rename the package or apps.
- Goal: users browse food by category, search, pick options, add to an order (cart), create an account, log in, and later check out and track the drone.
- Rule: do NOT change my existing code or the way I have written it. Add new things on top of it, in the same style.

## Design (SkyBite theme)
- Brand name "SkyBite", tagline "Drone Food Delivery". It appears in `templates/includes/navbar.html`, `footer.html`, `base.html` (title), `home.html`, the auth pages and `accounts/account_activation_email.html`.
- All theme styles are in `greatkart/static/css/skybite.css` (colours at the top in `:root`). It loads after `bootstrap.css` and `ui.css`. New classes use the `sb-` prefix.
- Logo / favicon: `greatkart/static/images/skybite-icon.svg` (the navbar logo is inline SVG).
- `greatkart/static/js/skybite.js`: the drone map. DEMO mode on the home page (fake looping flight); ORDER mode on the track page (reads `data-status`, `data-flying-seconds`, `data-flight-seconds`, `data-status-url` from `#sbTrack` and polls the status JSON every 8 s). Loaded through `{% block extra_js %}` in `base.html`. The map markup is shared in `templates/includes/drone_map.html`.
- Prices are shown in Taka (`&#2547;`). Variation names stay `color` / `size` in the backend; the templates only show them as "Flavour" / "Portion".
- Home page shows real hardware specs of our drone and the project team / supervisor.

## Phases
- Done: home page, `category` app, `store` app (product list, category filter, product detail, pagination, search, reviews & ratings), `carts` app (session cart, variations, plus / minus / remove, tax and grand total, cart counter in the navbar), `accounts` app (custom user, register, email activation, login / logout, forgot / reset password, dashboard, my orders, edit profile, change password), `orders` app (checkout, Cash on delivery, order email, order complete, drone tracking page).
- Not done: online payment (needs a merchant account + API keys, for example SSLCommerz or bKash sandbox), real GPS from the drone (the track page uses time since take-off for now), deployment.

## Demo flow (for the presentation)
1. Add food to the cart (guest is fine) -> Checkout -> sign in -> the cart is still there -> fill delivery details -> Place order.
2. Order complete page -> "Track your drone".
3. In `/admin/` -> Orders -> change the status: New -> Preparing -> Packed -> Flying -> Delivered (editable straight from the list).
4. The track page updates by itself (checks every 8 s). On "Flying" the drone flies on the map for `DEMO_FLIGHT_SECONDS` (120 s, in `orders/views.py`) and waits near the drop point until "Delivered".

## Stack
- Python + Django 6.1 (virtual environment in `env/`), Pillow for `ImageField`.
- Database: SQLite (`db.sqlite3`).
- Frontend: Django templates, Bootstrap 4, jQuery 2.0, Font Awesome 5 (all served from `greatkart/static/`).
- OS: Windows. IDE: PyCharm / VS Code.

## Commands
- Activate venv: `env\Scripts\activate`
- Run server: `python manage.py runserver`
- After any model change: `python manage.py makemigrations` then `python manage.py migrate`
- Admin user: `python manage.py createsuperuser` (asks for email, first name, last name, username, password)
- Quick check: `python manage.py check`

## Structure
- `greatkart/`: project settings, root `urls.py`, `views.py` (home page), and `static/` (css, js, fonts, images).
- `category/`: `Category` model (`category_name`, `slug`, `cat_image`); context processor `menu_links` gives `links` (all categories) to every template.
- `store/`: `Product`, `Variation` and `ReviewRating` models. `VariationManager` has `colors()` and `sizes()`. `Product` has `averageReview()`, `countReview()`, `get_reviews()`, `stars()`. Views: `store`, `product_detail`, `search` (name + description), `submit_review` (only users who ordered the dish; a second review updates the first).
- `carts/`: `Cart` and `CartItem` models. `_cart_id(request)` returns the session key, which is used as `Cart.cart_id`. Context processor `counter` gives `cart_count` to every template. Tax is 2% of the total.
- `accounts/`: custom user model `Account` (`AUTH_USER_MODEL = 'accounts.Account'`), login is by email (`USERNAME_FIELD = 'email'`), `MyAccountManager`, `RegisterForm`, `UserForm`. Username is made from the part of the email before `@`. New users have `is_active = False` until they click the activation link. Django gives a NEW session key on login and on password change, so `_keep_cart()` in `accounts/views.py` moves the cart to the new key (otherwise the cart would be empty). Login follows a safe `?next=`.
- `orders/`: `Order` (delivery details, `drop_point`, totals, `payment_method`, `status`, `flying_at`, `delivered_at`) and `OrderProduct` (price saved at order time, variations). Status steps: New, Preparing, Packed, Flying, Delivered, Cancelled. `Order.save()` sets `flying_at` / `delivered_at`. Order number = date + id. Placing an order reduces stock, empties the cart and emails a receipt.
- `templates/`: `base.html`, `home.html`, `includes/` (`navbar.html`, `footer.html`, `alerts.html`, `drone_map.html`, `dashboard_sidebar.html`, `orders_table.html`), `store/`, `accounts/`, `orders/`. Times are shown in Dhaka time with `|timezone:"Asia/Dhaka"` (settings keep `TIME_ZONE = 'UTC'`).
- `media/`: uploaded product and category images (served in development through `static()` in root `urls.py`).

## URL map
- `/` -> `home`
- `/store/` -> `store`, `/store/category/<category_slug>/` -> `products_by_category`, `/store/category/<category_slug>/<product_slug>/` -> `product_detail`, `/store/search/?keyword=` -> `search`
- `/cart/` -> `cart`, `/cart/cart_add/<product_id>/` -> `cart_add`, `/cart/remove_cart/<product_id>/<cart_item_id>/` -> `remove_cart`, `/cart/remove_cart_item/<cart_id>/<cart_item_id>/` -> `remove_cart_item`
- `/store/submit_review/<product_id>/` -> `submit_review`
- `/accounts/register/`, `/accounts/login/`, `/accounts/logout/`, `/accounts/activate/<uidb64>/<token>/`
- `/accounts/` and `/accounts/dashboard/` -> `dashboard`, `/accounts/my_orders/`, `/accounts/order/<order_number>/` -> `order_detail`, `/accounts/edit_profile/`, `/accounts/change_password/`
- `/accounts/forgotPassword/`, `/accounts/resetpassword_validate/<uidb64>/<token>/`, `/accounts/resetPassword/`
- `/orders/checkout/`, `/orders/place_order/` (POST), `/orders/order_complete/<order_number>/`, `/orders/track/<order_number>/`, `/orders/track/<order_number>/status/` (JSON)
- `/admin/`

## How I write code (follow this, do not "clean it up")
- Function-based views only. Do not convert anything to class-based views.
- A view builds a `context = {...}` dict and ends with `return render(request, '<app>/<page>.html', context)`.
- After a form action: `messages.success(...)` or `messages.error(...)` and then `return redirect('<url_name>')`. `MESSAGE_TAGS` maps error to Bootstrap `danger`, and `includes/alerts.html` shows the messages.
- Templates use `{% extends 'base.html' %}` with `{% block content %}`, and link with `{% url 'name' %}` or model `get_url()` methods, never hard-coded paths.
- Each app has its own `urls.py`, included from `greatkart/urls.py`.
- Models: `__str__` on every model, `get_url()` with `reverse()` for pages, slugs prepopulated in admin.
- Short comments in plain English like `# get the product`. Spacing is my own (for example `path('',views.home,name='home')`). Do not run black / autopep8 or reformat my files.
- Do not rename my variables, functions, URL names or templates, even if the spelling looks wrong (for example `is_cart_item_exits`), because templates and URLs depend on them.

## Important settings
- Email: Django 6.1 uses the `MAILERS` setting. In development the console backend prints the email in the terminal. Do NOT add `EMAIL_BACKEND`, `EMAIL_HOST` or other `EMAIL_*` settings next to `MAILERS`; Django 6.1 does not allow both together.
- `DEBUG = True` and the `SECRET_KEY` in `settings.py` are for development only. Say so when something must change for deployment, but do not change it on your own.

## How I want you to help
- Explain things simply. I am a student, still learning Django.
- Do not change my existing code unless I ask. If a fix needs a change in my code, first tell me which file and line, what the change does, and why.
- When adding a feature, follow the same patterns as above so the new code looks like I wrote it.
- When a model changes, remind me to run `makemigrations` and `migrate`.
- Remind me to test in the browser with `runserver` after each change (and to check the terminal for activation emails).
- Do not add new packages unless needed. If a feature needs one, say clearly which package and why.
- Write clear comments in new code so I can explain it.
- Reply in Bangla, but keep code, file names, Django terms and technical words in English.
