# OpenPOS Backend

Django REST Framework API for OpenPOS with JWT authentication, role-based access, products/inventory, and Swagger docs.

## Setup

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

## Roles

| Role | How created |
|------|-------------|
| **superadmin** | Django `createsuperuser` only (one super admin) |
| **admin** | Superadmin via Django admin or `create_admin` command |
| **user** | Website signup (always assigned user role) |

```bash
python manage.py seed_data

# Create superadmin (only ONE allowed — use unique email/username)
python manage.py create_superadmin \
  --email superadmin@openpos.com \
  --password yourpassword123 \
  --username superadmin

# Or interactive (username must not be "admin" if that already exists)
python manage.py createsuperuser

# Create admin user (separate from superadmin)
python manage.py create_admin --email admin@openpos.com --password yourpassword
```

> `admin@openpos.com` with username `admin` is a regular **admin**, not the superadmin. Use a different email/username when creating the superadmin.

## API Documentation (Swagger)

- Swagger UI: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- OpenAPI schema: http://localhost:8000/api/schema/

## Auth API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register (role: user) |
| POST | `/api/auth/login/` | Login |
| POST | `/api/auth/logout/` | Logout |
| POST | `/api/auth/refresh/` | Refresh token |
| GET | `/api/auth/me/` | Current user |
| PATCH | `/api/auth/profile/` | Update profile |

## Products API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products/lookups/` | Categories, origins, quantifiers |
| GET | `/api/products/` | List products with inventories |
| POST | `/api/products/` | Create product + inventory |
| GET | `/api/products/{id}/` | Product detail |
| PATCH | `/api/products/{id}/` | Update product |
| DELETE | `/api/products/{id}/` | Delete product |
| POST | `/api/products/{id}/add_inventory/` | Add inventory batch |

## Data Model

**Product:** barcode, name, visibility, category, purchase origin

**ProductInventory:** batch no, mfg/exp/purchase dates, purchase rate, size quantifier + value, sale rate, discount quantifier + rate

**Lookup tables:** Category, PurchaseOrigin, SizeQuantifier, DiscountRateQuantifier, Role

Seed defaults with `python manage.py seed_data`.
