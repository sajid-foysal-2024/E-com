# SkyBite — Autonomous Drone Food Delivery System

Web platform for our final-year CSE project **"Autonomous Drone Delivery System"** (CSE-4114, Group 02, Dept. of CSE, ShEC, University of Dhaka). Customers browse dishes by category, search, pick flavour and portion options, place orders with Cash on Delivery or demo bKash/Nagad checkout, and track drone delivery progress in real time.

## Tech Stack
- **Backend:** Python, Django 6.1 (virtual environment in `env/`), Pillow (`ImageField`)
- **Database:** SQLite (`db.sqlite3`)
- **Frontend:** Django templates, Bootstrap 4, jQuery, Font Awesome 5, custom Dark & Light theme (`greatkart/static/css/skybite.css`)

## Key Features
- **Menu & Store (`category`, `store`):** 8 categories, 36 dishes (Bangladeshi, Western, Asian), Flavour & Portion variations, search, 3x3 pagination, price/name sorting, and verified-buyer star reviews.
- **Cart & Payload Check (`carts`):** Session-based cart (preserved across login), stock validation, 2% VAT, flat ৳60 drone delivery charge, and live 500 g F450 quadcopter payload meter.
- **Checkout & Demo Payments (`orders`):** Delivery details with drop point (`Rooftop`, `Front gate`, `Balcony`, `Open yard`), Cash on Delivery, interactive demo **bKash** & **Nagad** sandbox gateway with transaction records, printable order receipts, and customer order cancellation (`New` / `Preparing`) with automatic stock restore.
- **Drone Tracking (`orders`, `greatkart/static/js/skybite.js`):** Live status steps (`New -> Preparing -> Packed -> Flying -> Delivered`) polled every 8 seconds with simulated flight map telemetry.
- **Accounts (`accounts`):** Custom email-based authentication (`Account`), registration with email activation, login/logout, forgot/reset password, dashboard, order history, profile edit, and password change.

## Project Structure
- `greatkart/` — project settings, root `urls.py`, home view, `tests.py`, and static assets (`css`, `js`, `fonts`, `images`).
- `category/` — `Category` model and `menu_links` context processor.
- `store/` — `Product`, `Variation`, and `ReviewRating` models, menu/category/search/detail/review views.
- `carts/` — `Cart` and `CartItem` models, session cart views, and `counter` context processor.
- `accounts/` — custom `Account` user model, authentication, and customer dashboard views.
- `orders/` — `Payment`, `Order`, and `OrderProduct` models, checkout, demo payment gateway, order cancel, and drone tracking views.
- `templates/` — shared layout (`base.html`), partials (`includes/`), and app templates.
- `media/` — uploaded product and category images.

## Setup & Commands (Windows)
```powershell
# 1. Activate virtual environment
.\env\Scripts\activate

# 2. Install dependencies (if setting up fresh)
pip install -r requirements.txt

# 3. Apply database migrations
python manage.py migrate

# 4. Create an admin user (optional)
python manage.py createsuperuser

# 5. Run the development server
python manage.py runserver
```

### Verification Commands
```powershell
python manage.py check
python manage.py test greatkart -v 2
```

## Demo Flow
1. Browse `/store/`, pick a dish with Flavour/Portion options, and add it to the cart.
2. Proceed to `/orders/checkout/`, sign in (cart stays saved), enter delivery details, and choose **bKash (Demo)**, **Nagad (Demo)**, or **Cash on delivery**.
   - **bKash Demo:** `01700000001` | OTP `123456` | PIN `12345`
   - **Nagad Demo:** `01800000001` | OTP `123456` | PIN `1234`
3. Open **"Track your drone"** from the order confirmation page.
4. In `/admin/` -> **Orders**, update the order status (`New -> Preparing -> Packed -> Flying -> Delivered`); the tracking page updates automatically every 8 seconds.

## Development Notes
- Email uses Django 6.1 `MAILERS` with the console backend in development (activation, password reset, and order receipt emails print in the terminal).
- `DEBUG = True` and the development `SECRET_KEY` in `greatkart/settings.py` are for local development only; set `DEBUG = False`, `ALLOWED_HOSTS`, and environment-backed secrets before public deployment.
