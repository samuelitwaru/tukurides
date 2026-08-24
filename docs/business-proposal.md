---
noteId: "26dec590722b11f1a461ed42b64c0492"
tags: []

---

# TukuRides — Business Proposal

> An Uber-style mobile platform connecting passengers and cargo shippers with tricycle (tuku) operators in Uganda's secondary cities.

---

## 1. The Core Concept & Operational Model

### What is a Tuku?

A *tuku* is a motorised tricycle — a three-wheeled vehicle widely used in Uganda's upcountry towns such as **Gulu, Arua, and Jinja**. Unlike boda-bodas (motorcycle taxis) which dominate Kampala, tukus are the dominant mode of transport in secondary cities where road conditions favour slower, more stable three-wheeled vehicles. They serve two distinct functions:

| Category | Primary Use |
|---|---|
| **Passenger Tuku** | Short-distance commuting, market trips, school runs |
| **Cargo Tuku** | Last-mile delivery, market goods, small freight within town |

### The Problem

Tuku operators currently work entirely through informal street-hailing or personal phone contacts. This creates:

- **Unpredictable wait times** for passengers and shippers
- **Price opacity** — fares are negotiated individually, often inflated for non-locals
- **No safety accountability** — no rider tracking, no trip records
- **Idle time for operators** — riders cruise looking for customers, burning fuel with no earnings

### The Solution

TukuRides is a two-sided mobile marketplace connecting riders (tuku operators) with passengers and small businesses needing cargo transport. Users book via app; the nearest available tuku is dispatched; fares are fixed and transparent; both parties are tracked in real time.

### Operational Model

```
Passenger / Shipper (app)
        │
        ▼  request + location
  TukuRides Platform
        │
        ▼  matched dispatch
  Tuku Operator (app)
        │
        ▼  ride / delivery completed
  Payment settled (mobile money / cash)
```

**Two distinct product lines from day one:**

1. **TukuRide** — on-demand passenger trips. Fixed per-kilometre fare, surge pricing during peak market hours.
2. **TukuDeliver** — cargo bookings with weight/volume declaration, pickup + drop-off addresses, and optional proof-of-delivery photo.

---

## 2. Business & Revenue Model

### Revenue Streams

| Stream | Mechanism | Take Rate |
|---|---|---|
| **Platform commission** | % of every completed trip/delivery fare | 15% (passenger), 18% (cargo) |
| **Subscription — operators** | Monthly fee for premium operators (priority dispatch, analytics dashboard) | UGX 30,000 / month |
| **Subscription — businesses** | Monthly account for SMEs with recurring deliveries | UGX 80,000 / month |
| **Surge & scheduling fees** | Pre-booked scheduled rides, market-day surge | Variable |
| **Advertising** | Hyperlocal ads on the passenger app from local businesses | CPM / flat fee |

### Why the Commission Model Works Here

Mobile money penetration in northern and eastern Uganda (MTN MoMo, Airtel Money) means digital payment rails exist without requiring card infrastructure. Fares are small (UGX 2,000–15,000 per trip), so operator buy-in is easier — the platform's value (more customers, zero idle cruising) justifies the commission.

### Customer Segments

**Demand side:**
- Urban commuters (office workers, students, market traders)
- Small businesses and traders needing same-day cargo delivery within town
- NGO/aid sector staff (large employer base in Gulu and Arua)

**Supply side:**
- Individual tuku owner-operators
- Small fleet owners (2–10 tukus) managing through a single account

### Unit Economics (per trip, passenger)

| Item | Value |
|---|---|
| Average fare | UGX 5,000 |
| Platform commission (15%) | UGX 750 |
| Mobile money settlement fee (~1%) | UGX 50 |
| **Net revenue per trip** | **UGX 700** |
| Target trips/day (at scale, one city) | 150 |
| **Daily platform revenue (1 city)** | **UGX 105,000** |

---

## 3. Financials & Investment Metrics

### Startup Cost Estimate (Pilot — 1 City, 12 Months)

*All figures in UGX at a rate of 1 USD = UGX 3,700*

| Category | Cost (UGX) |
|---|---|
| Mobile app development (Flutter, Android-first) | UGX 66,600,000 |
| Backend API + real-time socket server (cloud hosting) | UGX 22,200,000 |
| Rider onboarding & device subsidy (50 operators) | UGX 18,500,000 |
| Marketing & community launch (3 months) | UGX 14,800,000 |
| Operations & staff (city manager, support) | UGX 44,400,000 |
| Legal, compliance, banking setup | UGX 7,400,000 |
| Contingency (15%) | UGX 26,085,000 |
| **Total Seed Requirement** | **~UGX 199,985,000** |

### Break-even Analysis

Assuming Gulu pilot city:

- Target: **150 completed trips/day** within 6 months of launch
- Net revenue at 150 trips/day: ~UGX 105,000/day → ~UGX 3,150,000/month
- Monthly operating burn: ~UGX 16,650,000
- Break-even trip volume: **~793 trips/day** (driven by platform operating costs, not trip target)
- Realistic break-even timeline: **Month 18–24** (post multi-city expansion)

### 3-Year Revenue Projection

*Annual revenue = daily trips × UGX 700 net/trip × 365 days*

| Year | Cities | Daily Trips | Annual Revenue (UGX) |
|---|---|---|---|
| Y1 | 1 (Gulu) | 150 avg | UGX 38,325,000 |
| Y2 | 3 (+ Arua, Jinja) | 600 avg | UGX 153,300,000 |
| Y3 | 6 cities | 1,750 avg | UGX 447,125,000 |

### Key Investment Metrics

| Metric | Target |
|---|---|
| CAC (Customer Acquisition Cost) | < UGX 9,250 per passenger |
| LTV (Lifetime Value, passenger) | UGX 129,500+ (over 18 months) |
| LTV:CAC ratio | > 14:1 |
| Gross margin (at scale) | ~68% |
| Payback period on pilot investment | 30 months |

---

## 4. Timeline & Execution Speed

### Phase 0 — Foundation (Months 1–2)

- [ ] Finalise app MVP (passenger app, rider app, dispatch backend)
- [ ] Recruit and onboard 30–50 tuku operators in Gulu
- [ ] Establish mobile money collection accounts (MTN MoMo for Business)
- [ ] Hire city operations manager (local hire, Gulu-based)

### Phase 1 — Gulu Pilot Launch (Months 3–6)

- [ ] Soft launch: invite-only for 200 beta passengers
- [ ] Collect NPS, trip completion rate, cancellation rate weekly
- [ ] Iterate on dispatch algorithm and fare structure based on real data
- [ ] Public launch: radio spots, market activations, referral programme

### Phase 2 — Gulu Stabilisation + Cargo Launch (Months 7–9)

- [ ] Launch TukuDeliver for small businesses
- [ ] Onboard first 10 SME cargo accounts
- [ ] Introduce operator subscription tier
- [ ] Target: 150 daily trips, <8% cancellation rate

### Phase 3 — Multi-City Expansion (Months 10–18)

- [ ] Replicate playbook in Arua (Month 10) and Jinja (Month 14)
- [ ] Centralise dispatch and support operations
- [ ] Raise Series A / growth funding based on Gulu traction data

### Phase 4 — Scale & Ecosystem (Year 2–3)

- [ ] 6+ cities
- [ ] B2B logistics contracts (NGOs, agri-input distributors)
- [ ] Explore tuku fleet financing partnerships with microfinance institutions

---

## 5. Risk & Scalability Analysis

### Risk Matrix

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Low smartphone penetration among operators | High | High | Provide subsidised Android devices to top operators; allow USSD fallback for trip acceptance |
| Operator resistance to commission model | Medium | High | Launch with 0% commission for first 3 months; emphasise volume of new customers |
| Inconsistent mobile money connectivity | Medium | Medium | Support both MTN MoMo and Airtel Money; allow cash-out with platform reconciliation |
| Competitor replication by Uber/SafeBoda | Low | High | Hyperlocal focus + local brand loyalty are the moat; establish in 3+ cities before national players notice |
| Regulatory friction (transport authority) | Medium | Medium | Engage Gulu City Authority early; position as formalising, not disrupting, existing operators |
| Trip safety incidents | Low | Very High | In-app SOS button, trip sharing with contacts, operator ID verification, incident response protocol |
| Seasonal demand dips | Medium | Low | Cargo vertical provides counter-cyclical demand (harvest seasons, market days) |

### Scalability Levers

**Geographic:** The tuku-as-dominant-transport pattern repeats across 15+ upcountry Ugandan towns, then extends to similar markets in South Sudan (Juba), DRC (Bunia), and Rwanda's secondary towns.

**Vertical expansion:** Once the fleet network exists, adding adjacent services (ambulance-tuku partnerships with health NGOs, school run subscriptions, agri-input last-mile delivery) requires minimal incremental infrastructure.

**Data moat:** Trip density data from secondary cities is commercially valuable to FMCG companies, NGOs, and government planners — a long-term revenue diversification opportunity.

**Operator network effects:** Every additional rider on the platform reduces wait times, which improves passenger retention, which makes the platform more attractive to new riders — a classic two-sided flywheel.

---

## Summary

TukuRides targets an underserved, structurally similar transport market to what Uber solved in 2009 — but in Uganda's secondary cities where the dominant vehicle is the tricycle, not the car. The capital requirement is modest (UGX 200M for a credible pilot), the mobile money payment infrastructure already exists, and the cargo vertical provides a second revenue line with higher margins and B2B stickiness. The primary execution risk is operator onboarding speed, mitigated by a commission holiday and device subsidy programme. A successful Gulu pilot provides the proof-of-concept to raise growth capital and replicate across 15+ addressable cities in the region.
