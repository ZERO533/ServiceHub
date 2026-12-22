# ServiceHub

A minimal India-focused Django marketplace for local services, shopping, and cash-on-service/delivery fulfilment.

## Run locally

1. `py -m venv .venv`
2. `.venv\Scripts\activate`
3. `py -m pip install Django`
4. `copy .env.example .env` and set development values if needed.
5. `py manage.py migrate`
6. `py manage.py runserver`

Open `http://127.0.0.1:8000/`. Use `py manage.py createsuperuser` to access `/admin/` and create categories or approve providers.

## Checks

Run `py manage.py test` and `py manage.py check`.

## Configuration

`SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` are environment-driven. Local development uses SQLite; configure PostgreSQL before production. Payments are explicitly cash-on-service or cash-on-delivery and require no keys.

## India marketplace capabilities

- The service selector contains 30 seeded categories, from home cleaning to event services. Food, grocery, medicine, local store, and delivery categories can be used by merchants in the product/order workflow; all categories can be used for services.
- Providers can set coverage PIN codes, service radius, working hours, and flexible pricing (fixed, hourly, distance, weight, area, quantity, daily, or custom quote).
- Providers, merchants, and delivery partners can submit a private PDF/JPG/PNG document for staff verification. Documents are stored outside public static paths and are only downloadable through the staff-only review endpoint.
- Face verification requires explicit consent and accepts a private selfie plus optional liveness video for staff review. Automated biometric comparison is deliberately not enabled until a vetted provider, consent/retention policy, and production security review are in place.
- Refund requests are review records only. ServiceHub neither guarantees nor automatically processes refunds.
