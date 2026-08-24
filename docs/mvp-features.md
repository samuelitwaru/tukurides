---
noteId: "61dfb8b0673711f18061f52d3873078d"
tags: []

---

# TukuRides MVP Features

## Overview

TukuRides is a ride-ordering service connecting passengers to riders via a mobile app. The system is built on a dual-server backend (HTTP + WebSocket) shared by both Passenger and Rider Flutter apps, with a central database.

---

## Architecture Summary

| Layer | Technology |
|---|---|
| HTTP API Server | Python |
| Socket API Server | Node.js |
| Mobile Apps | Flutter (Passenger & Rider) |
| Database | Shared between both servers |

The HTTP server handles request-response flows (authentication, ride booking, payments). The Socket server handles real-time, bidirectional events (order notifications, ride status updates).

---

## User Roles

- **Admin** — manages and onboards riders onto the platform
- **Rider** — receives and fulfills ride orders
- **Passenger** — books and pays for rides

---

## Admin Features

### 1. Rider Onboarding
The admin manually registers riders onto the platform before they can go live.

**Required fields:**
- Full name
- Phone number
- National ID / driver's license number
- Vehicle details (make, model, plate number)
- Profile photo

**Flows:**
- Admin creates a rider account
- Rider receives credentials (SMS or email) to log in
- Admin can activate or deactivate a rider account

---

## Rider Features

### 1. Authentication
- Login with phone number and password (credentials issued during onboarding)
- Session management via JWT

### 2. Receive Notification on New Order
- Rider app maintains a persistent WebSocket connection to the Socket server
- When a passenger places an order, the Socket server pushes a real-time notification to nearby available riders
- Notification includes pickup location, estimated distance, and fare

### 3. View Order
- Rider can view full order details:
  - Passenger pickup location (map pin + address)
  - Destination
  - Estimated fare
  - Time of request

### 4. Accept Order
- Rider taps "Accept" to claim the order
- Socket server marks the order as accepted and notifies the passenger in real time
- Rider's location is shared with the passenger after acceptance
- Only one rider can accept a given order (first-accept wins)

### 5. View Passenger Details
- After accepting, the rider sees:
  - Passenger name
  - Passenger phone number (for calling if needed)
  - Pickup address

### 6. Start Ride
- Rider taps "Start Ride" once they have picked up the passenger
- Order status changes to `in_progress`
- Passenger app is notified via Socket server

### 7. End Ride
- Rider taps "End Ride" at the destination
- Order status changes to `completed`
- Fare is finalized and payment is triggered on the passenger's side
- Ride summary is stored in the database

---

## Passenger Features

### 1. Signup
- Self-registration via the Passenger app
- **Required fields:** full name, phone number, password
- Phone number verified via OTP (SMS)
- Session management via JWT

### 2. Order a Ride
- Passenger inputs pickup location and destination
- App displays estimated fare before confirming
- On confirm, order is sent to the HTTP server and broadcast to available riders via Socket server
- Passenger sees a "Waiting for rider" state with real-time updates

### 3. Cancel Order
- Passenger can cancel before a rider accepts (free cancellation)
- Cancellation after acceptance may have a policy (out of scope for MVP — implement as allowed up to ride start)
- Order status changes to `cancelled`; rider is notified via Socket server

### 4. View Payment Methods
- Passenger can view a list of their saved payment methods
- Supported types (MVP): Mobile Money

### 5. Set Payment Method
- First-time setup: passenger adds a Mobile Money number or other supported method
- Payment method is saved to their profile via the HTTP API

### 6. Change Payment Method
- Passenger can switch between saved payment methods before or after placing an order (before ride starts)
- New default is persisted via the HTTP API

---

## Data Models (High-Level)

### User (Passenger)
```
id, name, phone, password_hash, otp_verified, created_at
```

### Rider
```
id, name, phone, password_hash, license_number, vehicle_make, vehicle_model,
plate_number, photo_url, is_active, created_at
```

### Order
```
id, passenger_id, rider_id, pickup_lat, pickup_lng, pickup_address,
destination_lat, destination_lng, destination_address, status
[pending | accepted | in_progress | completed | cancelled],
fare, payment_method_id, created_at, started_at, ended_at
```

### PaymentMethod
```
id, passenger_id, type [mobile_money], account_number, is_default, created_at
```

---

## Real-Time Event Flow (Socket Server)

| Event | Direction | Trigger |
|---|---|---|
| `new_order` | Server → Riders | Passenger places an order |
| `order_accepted` | Server → Passenger | Rider accepts the order |
| `ride_started` | Server → Passenger | Rider starts the ride |
| `ride_ended` | Server → Passenger | Rider ends the ride |
| `order_cancelled` | Server → Rider | Passenger cancels the order |

---

## HTTP API Endpoints (High-Level)

### Auth
- `POST /auth/passenger/signup`
- `POST /auth/passenger/verify-otp`
- `POST /auth/passenger/login`
- `POST /auth/rider/login`

### Admin
- `POST /admin/riders` — create rider
- `PATCH /admin/riders/:id/status` — activate/deactivate

### Orders
- `POST /orders` — place order
- `PATCH /orders/:id/cancel` — cancel order
- `GET /orders/:id` — get order details

### Payment Methods
- `GET /passengers/:id/payment-methods`
- `POST /passengers/:id/payment-methods`
- `PATCH /passengers/:id/payment-methods/:methodId/default`

---

## Out of Scope for MVP

- In-app map / GPS tracking
- Fare calculation based on distance (MVP can use a flat rate or manual input)
- Ratings and reviews
- Ride history and receipts
- Push notifications (MVP uses WebSocket only)
- Multiple vehicle types
- Surge pricing
