---
noteId: "8d8b1ab06ef611f1b934296accacae84"
tags: []

---

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TukuRides is a ride-ordering platform (like Uber for motorcycle taxis) connecting passengers and riders via Flutter mobile apps. This repo contains the **Python/Django HTTP API server** — one of three backend components:

| Component | Tech | Location |
|---|---|---|
| HTTP API Server | Python / Django | This repo (`tuku_http/`) |
| Socket API Server | Node.js | Separate repo |
| Mobile Apps | Flutter | Separate repo (Passenger & Rider) |

The HTTP server handles request-response flows (auth, booking, payments). The Node.js Socket server handles real-time events (order notifications, ride status updates) via WebSocket.

## Running the Project

All Django commands run from inside `tuku_http/`:

```bash
cd tuku_http
python manage.py runserver        # Start dev server at http://localhost:8000
python manage.py migrate          # Apply database migrations
python manage.py createsuperuser  # Create an admin user for portal access
python manage.py makemigrations   # Generate new migrations after model changes
```

No `requirements.txt` exists in this repo — install Django manually (`pip install django`).

## Architecture

### Apps

**`core/`** — data layer only. All domain models live here; no views.

**`portal/`** — web-based admin UI for managing riders and platform data. Fully functional CRUD for Riders, Tukus, and Payment Methods. Passengers and Orders appear in the sidebar but are not yet wired up.

### URL Structure

```
/admin/     → Django admin
/portal/    → Admin portal (login required, admin role only)
```

### Auth Model

Custom user model at `core.User` (set via `AUTH_USER_MODEL`). Users have a `role` field (`admin`, `rider`, `passenger`). Phone number is the login identifier, stored as `phone_code` + `phone_number` with a computed `phone` property.

Portal views are protected by the `@admin_required` decorator defined in `portal/views.py`.

### Domain Models (all in `core/models.py`)

- **User** — base auth model with role, phone number, name
- **Passenger** (OneToOne → User) — OTP verification state
- **Rider** (OneToOne → User) — license number
- **Tuku** (vehicle, FK → Rider) — make, model, plate number, type (passenger/cargo), availability
- **PaymentMethod** (FK → Passenger) — mobile money account, default flag
- **Order** (FK → Passenger, Tuku, PaymentMethod) — coordinates, addresses, status, fare, timestamps

Order statuses: `pending → accepted → in_progress → completed` or `cancelled`.

### Portal Patterns

- Templates use Tailwind CSS via CDN (no build step)
- List views support search, column sorting (via `sort_url`/`sort_icon` template tags in `portal/templatetags/portal_tags.py`), and inline edit/delete actions
- Forms split phone input into `phone_code` + `phone_number` fields and style widgets with Tailwind classes inline
- All portal views return full-page Django templates (no AJAX/SPA)

### HTTP API Endpoints (not yet implemented)

The MVP specification (`docs/mvp-features.md`) defines these planned endpoints:

```
POST /auth/passenger/signup
POST /auth/passenger/verify-otp
POST /auth/passenger/login
POST /auth/rider/login
POST /orders
PATCH /orders/:id/cancel
GET  /orders/:id
GET  /passengers/:id/payment-methods
POST /passengers/:id/payment-methods
PATCH /passengers/:id/payment-methods/:methodId/default
```

These are to be implemented as Django views/DRF endpoints in a future `api/` app.

## Key Constraints

- The `django-portal-crud` skill (`/django-portal-crud`) can generate complete CRUD for any model — use it instead of hand-writing portal views.
- Sidebar links for **Passengers** and **Orders** in `portal/templates/portal/sidebar.html` are placeholders; adding CRUD for those is the next expected work.
- Database is SQLite for development; the SQLite file (`tuku_http/db.sqlite3`) is gitignored.
- `settings.py` is development-only — `DEBUG=True`, `ALLOWED_HOSTS=[]`, hardcoded `SECRET_KEY`.
