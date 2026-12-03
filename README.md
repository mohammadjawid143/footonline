# 🍔 FoodOnline — Multi-Vendor Food Marketplace

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2_LTS-092E20?logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-supported-316192?logo=postgresql&logoColor=white)
![Status](https://img.shields.io/badge/Status-development-orange)

FoodOnline is a Django marketplace connecting customers with independently managed restaurant menus. This revised development version includes customer and vendor registration, approval, menu management, public restaurant discovery, a cart and multi-vendor checkout with cash on delivery.

## Features

- Custom email-based authentication, separate activation and password reset tokens, role-based dashboards, password change, and account profile settings.
- Restaurant registration, private license storage, administrative approval, and vendor-specific menu management.
- Public listings and restaurant search by name, food or city; only active approved restaurants and available foods are orderable.
- Customer cart with quantity updates and removal; server-calculated prices and review of changes before checkout.
- Transactional checkout that creates one order plus restaurant-specific suborders, preserves item prices, and prevents replay of the same checkout key.
- Customer order history and restaurant order management with restricted status transitions.
- Cash on delivery only; no real online payment, delivery provider, tax or fee calculation is implemented.
- Django admin, migration files, automated regression tests and GitHub Actions configuration.

## Architecture

```text
accounts/          Authentication, profile, roles and email
vendor/            Restaurant registration, approval and private licenses
menu/              Food and category models, constraints and forms
marketplace/       Public discovery, cart, checkout, order history and status
foodonline_main/   Django settings, URL routing, canonical static assets
templates/         Server-rendered HTML
```

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER ||--o| VENDOR : owns
    VENDOR ||--o{ CATEGORY : manages
    CATEGORY ||--o{ FOOD_ITEM : contains
    USER ||--o{ CART_ITEM : adds
    FOOD_ITEM ||--o{ CART_ITEM : references
    USER ||--o{ ORDER : places
    ORDER ||--|{ VENDOR_ORDER : splits_into
    VENDOR ||--o{ VENDOR_ORDER : fulfills
    VENDOR_ORDER ||--|{ ORDER_ITEM : contains
```

## Local installation

Use Python 3.11–3.13. Django 5.2 supports Python 3.10+, but the CI matrix targets the versions above. A fresh installation can use SQLite without configuring PostgreSQL.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
Copy-Item .env-sample .env
```

Linux/macOS:

```bash
source .venv/bin/activate
cp .env-sample .env
```

```bash
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/
- Marketplace: http://127.0.0.1:8000/marketplace/

The default development mail backend prints activation and password reset links in the terminal. Open the link to activate a registered account. To send real emails, configure SMTP credentials in `.env`.

## PostgreSQL

For a real multi-user deployment use PostgreSQL, as SQLite does not provide the same row-level locking guarantees. Create the database and configure:

```dotenv
DB_ENGINE=postgresql
DB_NAME=foodonline
DB_USER=foodonline
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

Keep `.env`, private uploads and database backups out of Git. Set a strong random `SECRET_KEY`, `DEBUG=False`, allowed hosts, HTTPS and trusted origins before deployment.

## Try the complete local flow

1. Register a restaurant with a valid PNG/JPEG license and activate its account using the console email link.
2. In Django admin, approve the restaurant (`Vendor.is_approved`).
3. Sign in as the vendor and create a category and at least one food item.
4. Register and activate a separate customer account.
5. Search the marketplace, add food to the cart, adjust quantities and complete checkout with a delivery address.
6. Sign in as the vendor to update the suborder through Accepted → Preparing → Ready → Dispatched → Delivered.
7. As the customer, open order history to see each restaurant's status.

`CURRENCY_CODE` defaults to `USD`; choose the applicable currency before placing orders. Order prices and currency are preserved in history. The demo has no separate delivery fees or taxes.

## Upgrading an existing installation

Back up your database and public media first. Do **not** delete existing migrations. The revised code includes new migrations for account, menu, license storage and order tables. Existing data with case-insensitive duplicate email addresses or category names, non-positive food prices or cross-vendor category relationships must be corrected before migrating. The migration will stop with an explicit error instead of silently changing data.

Existing vendor license files must be moved from `media/vendor/license/` to `private_media/vendor/license/` before switching to the new storage; keep their relative names unchanged. For example, on a local Linux system, after backing up:

```bash
mkdir -p private_media/vendor/license
cp -a media/vendor/license/. private_media/vendor/license/
```

Verify that each license opens via the authenticated vendor/admin route, then remove the legacy public copies and ensure the web server never serves private files. A Django development URL blocks the old public path, but an external static file server needs its own configuration.

Previously active users are marked email-verified by migration. Previously inactive accounts cannot be distinguished from manually suspended accounts by old data alone; audit their `email_verified` flags before allowing activation links in an existing production database. Old activation tokens are intentionally invalidated; use Resend activation.

## Tests and deployment

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test --verbosity 2
python manage.py collectstatic --noinput
python manage.py check --deploy
```

The test suite covers activation, password validation/reset, tenant isolation, POST and CSRF checks, restaurant approval, cart privacy, order price snapshots, checkout replay and valid order transitions. CI is configured to run checks on Python 3.11–3.13. This revision was statically checked for Python syntax; Django runtime tests could not be run in the editing environment because Django was unavailable and package installation was blocked by network access. Run the commands above before production use.

The included IP throttling uses Django's default local-memory cache; use a shared cache and trustworthy reverse-proxy configuration in multi-worker production. Set secure HTTPS configuration, private storage permissions, database backups and appropriate logging. Serving user uploads on a separate media origin is recommended.

## Remaining production work

- Payment gateway integration with verified webhooks, refund and settlement handling.
- Delivery zones, opening hours, tax, delivery fee and currency-specific rounding rules.
- Reviews/ratings, promotions, notifications, and inventory.
- Production monitoring, distributed throttling, accessibility/browser tests and PostgreSQL concurrency tests.

## Author

[Mohammad Jawid](https://github.com/mohammadjawid143) · [Original repository](https://github.com/mohammadjawid143/footonline)

No project license was provided in the source archive.
