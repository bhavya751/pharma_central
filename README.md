# PharmaCentral

PharmaCentral is a Django + Django REST Framework (DRF) pharmacy management system scaffold with:

- Inventory (drugs) with **min-quantity** + **expiration date** tracking
- Customers + Debtors
- Sales with stock decrement and debtor balance updates (credit sales)
- String search across **drug name**, **drug code**, and **description**

## Run locally (Windows / PowerShell)

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run migrations:

```bash
python manage.py migrate
```

Create an admin user:

```bash
python manage.py createsuperuser
```

Start the server:

```bash
python manage.py runserver
```

Then open:

- Home: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`
- API root: `http://127.0.0.1:8000/api/`

## Key API endpoints

- Drugs CRUD: `GET/POST /api/inventory/drugs/`
- Drug string search: `GET /api/inventory/drugs/?search=amox`
- Inventory alerts:
  - `GET /api/inventory/alerts/`
  - `GET /api/inventory/alerts/?expiring_days=30`
- Customers CRUD: `GET/POST /api/customers/`
- Debtors CRUD: `GET/POST /api/debtors/`
- Sales:
  - `GET /api/sales/`
  - `POST /api/sales/` (creates sale + items, decrements stock, updates debtor balance)

### Example: create a sale

```json
{
  "customer": 1,
  "paid_amount": "50.00",
  "items": [
    { "drug": 1, "quantity": 2, "unit_price": "15.00" },
    { "drug": 2, "quantity": 1, "unit_price": "25.00" }
  ]
}
```

