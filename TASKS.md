# Tasks

## Completed
- Custom customer/provider user roles and profiles
- Service catalogue, filtering, provider CRUD
- Cash-on-service booking workflow and conflict validation
- Customer/provider dashboards and minimal responsive UI
- Migrations and focused automated tests
- All 30 India service categories seeded and manageable in Django admin
- Merchant products/orders, delivery assignment records, and delivery availability
- Private verification uploads, coverage settings, working hours, flexible pricing
- Consent-based private selfie/liveness submission and face-verification review workflow
- Complaint and refund-request records with status history

## Current
- Verify test suite and document the initial build

## Remaining
- Customer-facing provider approval badge refinements, actual duration-overlap availability, rescheduling
- Reviews interface, password reset/email verification, email notifications
- PostgreSQL production configuration, rate limiting, deployment setup

## Known limitations
- The service schedule detects same-time collisions; it does not yet account for duration overlap.
- Payments are recorded as cash-on-service only; no online gateway exists.
- Private uploads require production-grade encrypted storage, retention rules, malware scanning, and a privacy policy before launch.
- Automated biometric matching and SMS OTP are intentionally not implemented without vendor credentials and a privacy/security review.
