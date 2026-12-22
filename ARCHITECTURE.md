# Architecture

`accounts` owns the custom user, provider/merchant/delivery profiles, coverage details, working hours, and private verification documents. `marketplace` owns categories, services, flexible pricing, and reviews. `bookings` owns the booking state machine, notifications, complaints, and refund-request history. `orders` owns products, cash-on-delivery orders, and delivery assignments. `dashboard` assembles role-aware views.

SQLite is used locally. Production should use PostgreSQL. Sensitive configuration comes from environment variables. Verification files use a non-public media root and have a staff-only download view. Booking creation calls `full_clean()` inside an atomic transaction; the database has query indexes for provider schedule checks.
