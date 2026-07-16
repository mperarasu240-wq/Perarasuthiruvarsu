# Blood Donor Management System — Architecture Plan

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite, React Router v6, Axios, Recharts, Tailwind CSS |
| Backend | Python 3.11+ FastAPI, SQLAlchemy 2.0 (async), Alembic, Pydantic v2 |
| Database | PostgreSQL 15+ (native install) |
| Auth | JWT (access + refresh tokens), bcrypt hashing |
| Notifications | Twilio (SMS) + WebSocket (in-app alerts) |

---

## User Roles & Permissions (RBAC Matrix)

| Module | Admin | Donor | Hospital | Public |
|--------|-------|-------|----------|--------|
| Auth (Register / Login) | Yes | Yes | Yes | Yes |
| Donors (List / Create / Manage) | Yes | No | No | No |
| Donor Profile (Own) | Yes | Yes | No | No |
| Hospitals (List / Create / Manage) | Yes | No | No | No |
| Hospital Profile (Own) | Yes | No | Yes | No |
| Blood Inventory (Manage / View) | Yes | No | Yes | No |
| Emergency Blood Request (Create / Manage) | Yes | No | Yes | No |
| AI Blood Match (Find Eligible Donors) | Yes | No | Yes | No |
| Emergency Alerts (SMS / App Notification) | Yes | Automatic | Automatic | No |
| Donor Response (Accept / Decline) | Yes (View) | Yes | Yes (View) | No |
| Confirmed Donors (Track) | Yes | Yes (Own Status) | Yes | No |
| Donation Status (Pending / On the Way / Completed) | Yes | Yes | Yes | No |
| Donation History | Yes | Yes (Own) | Yes | No |
| Blood Donation Camps (Create / Manage) | Yes | No | No | No |
| Blood Donation Camps (View / Register) | Yes | Yes | Yes | Yes |
| Upcoming Blood Donation Camps (Location, Date & Time) | Yes | Yes | Yes | Yes |
| Dashboard & Analytics | Yes | No | Yes | No |

---

## System Architecture

```
┌─────────────────────────────────────┐
│        React + Vite Frontend        │
│  React Router v6 | AuthContext      │
│  WebSocket Client | Axios API Layer │
│  Pages: Admin / Donor / Hospital    │
└──────────────┬──────────────────────┘
               │ REST JSON / JWT
               │ WebSocket
┌──────────────▼──────────────────────┐
│         FastAPI Backend             │
│  Routers → Services → Models        │
│  AI Blood Match Engine              │
│  Emergency Alert Dispatcher         │
│  WebSocket Manager                  │
│  RBAC Middleware (Admin/Donor/Hosp) │
└──────────────┬──────────────────────┘
               │ SQLAlchemy asyncpg
┌──────────────▼──────────────────────┐
│           PostgreSQL                │
│  10 Tables: users, donors,          │
│  hospitals, blood_inventory,        │
│  donations, blood_requests,         │
│  emergency_alerts, donor_responses, │
│  blood_camps, camp_registrations    │
└─────────────────────────────────────┘
```

---

## Database Schema

### users
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL |
| role | ENUM('admin','donor','hospital') | NOT NULL |
| is_active | BOOLEAN | DEFAULT true |
| created_at | TIMESTAMP | DEFAULT NOW() |
| updated_at | TIMESTAMP | DEFAULT NOW() |

### donors
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| user_id | INTEGER | FK -> users.id, UNIQUE |
| first_name | VARCHAR(100) | NOT NULL |
| last_name | VARCHAR(100) | NOT NULL |
| date_of_birth | DATE | NOT NULL |
| blood_group | ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-') | NOT NULL |
| phone | VARCHAR(20) | NOT NULL |
| address | TEXT | |
| city | VARCHAR(100) | NOT NULL |
| state | VARCHAR(100) | NOT NULL |
| pincode | VARCHAR(10) | |
| latitude | FLOAT | for geo-matching |
| longitude | FLOAT | for geo-matching |
| last_donation_date | DATE | |
| is_available | BOOLEAN | DEFAULT true |
| medical_notes | TEXT | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### hospitals
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| user_id | INTEGER | FK -> users.id, UNIQUE |
| name | VARCHAR(200) | NOT NULL |
| phone | VARCHAR(20) | NOT NULL |
| address | TEXT | |
| city | VARCHAR(100) | NOT NULL |
| state | VARCHAR(100) | NOT NULL |
| pincode | VARCHAR(10) | |
| license_number | VARCHAR(100) | |
| contact_person | VARCHAR(100) | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### blood_inventory
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| blood_group | ENUM | NOT NULL |
| quantity_ml | FLOAT | NOT NULL |
| donation_id | INTEGER | FK -> donations.id |
| expiry_date | DATE | NOT NULL |
| status | ENUM('available','reserved','expired','used') | DEFAULT 'available' |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### donations
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| donor_id | INTEGER | FK -> donors.id |
| request_id | INTEGER | FK -> blood_requests.id (nullable, for emergency) |
| blood_group | ENUM | NOT NULL |
| quantity_ml | FLOAT | DEFAULT 450.0 |
| donation_date | DATE | |
| camp_id | INTEGER | FK -> blood_camps.id (nullable) |
| status | ENUM('pending','on_the_way','completed','rejected') | DEFAULT 'pending' |
| hemoglobin_level | FLOAT | |
| notes | TEXT | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### blood_requests
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| hospital_id | INTEGER | FK -> hospitals.id |
| blood_group | ENUM | NOT NULL |
| quantity_ml | FLOAT | NOT NULL |
| is_emergency | BOOLEAN | DEFAULT false |
| urgency | ENUM('low','medium','high','critical') | DEFAULT 'medium' |
| status | ENUM('pending','approved','fulfilled','rejected','matching') | DEFAULT 'pending' |
| patient_name | VARCHAR(200) | |
| patient_age | INTEGER | |
| diagnosis | TEXT | |
| requested_date | DATE | |
| fulfilled_date | DATE | |
| notes | TEXT | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### emergency_alerts
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| request_id | INTEGER | FK -> blood_requests.id |
| donor_id | INTEGER | FK -> donors.id |
| alert_type | ENUM('sms','app') | NOT NULL |
| alert_status | ENUM('sent','delivered','failed') | DEFAULT 'sent' |
| sent_at | TIMESTAMP | DEFAULT NOW() |
| message | TEXT | |

### donor_responses
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| alert_id | INTEGER | FK -> emergency_alerts.id |
| donor_id | INTEGER | FK -> donors.id |
| response | ENUM('accepted','declined','no_response') | DEFAULT 'no_response' |
| response_time | TIMESTAMP | |
| estimated_arrival_minutes | INTEGER | |
| notes | TEXT | |
| created_at | TIMESTAMP | |

### confirmed_donors
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| request_id | INTEGER | FK -> blood_requests.id |
| donor_id | INTEGER | FK -> donors.id |
| donation_id | INTEGER | FK -> donations.id (nullable) |
| status | ENUM('confirmed','on_the_way','arrived','completed','cancelled') | DEFAULT 'confirmed' |
| confirmed_at | TIMESTAMP | DEFAULT NOW() |
| notes | TEXT | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### blood_camps
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| name | VARCHAR(200) | NOT NULL |
| description | TEXT | |
| address | TEXT | NOT NULL |
| city | VARCHAR(100) | NOT NULL |
| state | VARCHAR(100) | NOT NULL |
| pincode | VARCHAR(10) | |
| camp_date | DATE | NOT NULL |
| start_time | TIME | NOT NULL |
| end_time | TIME | NOT NULL |
| organizer | VARCHAR(200) | |
| contact_phone | VARCHAR(20) | |
| status | ENUM('upcoming','ongoing','completed','cancelled') | DEFAULT 'upcoming' |
| max_capacity | INTEGER | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### camp_registrations
| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| camp_id | INTEGER | FK -> blood_camps.id |
| donor_id | INTEGER | FK -> donors.id |
| registration_date | DATE | |
| status | ENUM('registered','attended','no_show') | DEFAULT 'registered' |
| created_at | TIMESTAMP | |

---

## Backend — FastAPI Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── donor.py
│   │   ├── hospital.py
│   │   ├── blood_inventory.py
│   │   ├── donation.py
│   │   ├── blood_request.py
│   │   ├── emergency_alert.py
│   │   ├── donor_response.py
│   │   ├── confirmed_donor.py
│   │   ├── blood_camp.py
│   │   └── camp_registration.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── donor.py
│   │   ├── hospital.py
│   │   ├── blood_inventory.py
│   │   ├── donation.py
│   │   ├── blood_request.py
│   │   ├── emergency_alert.py
│   │   ├── donor_response.py
│   │   ├── confirmed_donor.py
│   │   ├── blood_camp.py
│   │   └── dashboard.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── donors.py
│   │   ├── hospitals.py
│   │   ├── inventory.py
│   │   ├── donations.py
│   │   ├── requests.py
│   │   ├── match.py
│   │   ├── alerts.py
│   │   ├── responses.py
│   │   ├── confirmed_donors.py
│   │   ├── camps.py
│   │   └── dashboard.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── donor_service.py
│   │   ├── hospital_service.py
│   │   ├── inventory_service.py
│   │   ├── donation_service.py
│   │   ├── request_service.py
│   │   ├── match_service.py
│   │   ├── alert_service.py
│   │   ├── response_service.py
│   │   ├── confirmed_donor_service.py
│   │   ├── camp_service.py
│   │   └── dashboard_service.py
│   └── utils/
│       ├── __init__.py
│       ├── security.py
│       ├── validators.py
│       ├── geo.py
│       └── blood_compatibility.py
├── alembic/
│   ├── env.py
│   └── versions/
├── alembic.ini
├── requirements.txt
└── .env
```

---

## API Endpoints Summary

### Auth
| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| POST | /api/auth/refresh | Authenticated |
| GET | /api/auth/me | Authenticated |

### Donors
| Method | Endpoint | Access |
|--------|----------|--------|
| GET/POST | /api/donors | Admin |
| GET/PUT/DELETE | /api/donors/{id} | Admin, Donor(own) |
| GET | /api/donors/{id}/donations | Admin, Donor(own) |
| GET | /api/donors/{id}/eligibility | Admin, Donor(own) |

### Hospitals
| Method | Endpoint | Access |
|--------|----------|--------|
| GET/POST | /api/hospitals | Admin |
| GET/PUT/DELETE | /api/hospitals/{id} | Admin, Hospital(own) |

### Inventory
| Method | Endpoint | Access |
|--------|----------|--------|
| GET/POST | /api/inventory | Admin, Hospital |
| GET/PUT | /api/inventory/{id} | Admin |
| GET | /api/inventory/summary | Admin, Hospital |
| GET | /api/inventory/blood-group/{group} | Admin, Hospital |

### Donations
| Method | Endpoint | Access |
|--------|----------|--------|
| GET/POST | /api/donations | Admin, Donor |
| GET | /api/donations/{id} | Admin, Donor(own) |
| PUT | /api/donations/{id}/status | Admin, Donor(own status update) |
| GET | /api/donations/history | Admin, Donor(own), Hospital |

### Blood Requests
| Method | Endpoint | Access |
|--------|----------|--------|
| GET/POST | /api/requests | Admin, Hospital |
| GET | /api/requests/{id} | Admin, Hospital(own) |
| PUT | /api/requests/{id}/status | Admin |
| POST | /api/requests/{id}/emergency | Hospital |

### AI Blood Match
| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /api/match/find-donors | Admin, Hospital |
| GET | /api/match/results/{request_id} | Admin, Hospital |

### Emergency Alerts
| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /api/alerts/send | Admin (auto-triggered on emergency) |
| GET | /api/alerts | Admin |
| GET | /api/alerts/donor/{donor_id} | Donor(own) |
| WS | /ws/alerts | Donor (real-time) |

### Donor Responses
| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /api/responses/{alert_id}/accept | Donor(own) |
| POST | /api/responses/{alert_id}/decline | Donor(own) |
| GET | /api/responses/{request_id} | Admin, Hospital |

### Confirmed Donors
| Method | Endpoint | Access |
|--------|----------|--------|
| GET | /api/confirmed-donors/{request_id} | Admin, Hospital |
| POST | /api/confirmed-donors/{response_id}/confirm | Admin |
| PUT | /api/confirmed-donors/{id}/status | Admin, Donor(own status) |
| GET | /api/confirmed-donors/donor/{donor_id} | Donor(own) |

### Blood Camps
| Method | Endpoint | Access |
|--------|----------|--------|
| GET | /api/camps | Public |
| GET | /api/camps/upcoming | Public |
| POST | /api/camps | Admin |
| GET/PUT/DELETE | /api/camps/{id} | Admin |
| POST | /api/camps/{id}/register | Donor |
| GET | /api/camps/{id}/registrations | Admin |

### Dashboard
| Method | Endpoint | Access |
|--------|----------|--------|
| GET | /api/dashboard/stats | Admin, Hospital |
| GET | /api/dashboard/blood-group-distribution | Admin, Hospital |
| GET | /api/dashboard/donation-trends | Admin, Hospital |
| GET | /api/dashboard/request-trends | Admin, Hospital |
| GET | /api/dashboard/recent-activity | Admin, Hospital |
| GET | /api/dashboard/emergency-stats | Admin |
| GET | /api/dashboard/upcoming-camps | Admin, Hospital |

---

## Emergency Blood Request — Full Workflow

```
Step 1: Hospital creates emergency blood request
   POST /api/requests { is_emergency: true, blood_group, quantity_ml, urgency }

Step 2: System auto-triggers AI Blood Match
   POST /api/match/find-donors { request_id, blood_group, hospital_lat, hospital_lng }
   → Finds eligible donors: matching/compatible blood group + nearby location + available + not in cooldown

Step 3: Emergency Alerts sent to matched donors
   POST /api/alerts/send { request_id, donor_ids[] }
   → SMS via Twilio + In-App via WebSocket

Step 4: Donors respond (Accept/Decline)
   POST /api/responses/{alert_id}/accept { estimated_arrival_minutes }
   POST /api/responses/{alert_id}/decline
   → Hospital & Admin see real-time responses

Step 5: Admin/Hospital confirms accepted donors
   POST /api/confirmed-donors/{response_id}/confirm
   → Status: "confirmed" → donor notified to proceed

Step 6: Donor updates donation status
   PUT /api/donations/{id}/status { status: "on_the_way" }
   PUT /api/donations/{id}/status { status: "completed" }
   → Status flow: pending → on_the_way → completed

Step 7: Upon completion, blood inventory is credited
   → Admin fulfills the request, inventory debited
```

---

## Donation Status State Machine

```
  pending ──→ on_the_way ──→ completed
     │                          │
     └──────── rejected ────────┘
```

---

## Frontend — React + Vite Project Structure

```
frontend/
├── index.html
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── postcss.config.js
├── tsconfig.json
├── public/
│   └── favicon.ico
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── index.css
    ├── api/
    │   ├── client.ts
    │   ├── auth.ts
    │   ├── donors.ts
    │   ├── hospitals.ts
    │   ├── inventory.ts
    │   ├── donations.ts
    │   ├── requests.ts
    │   ├── camps.ts
    │   ├── match.ts
    │   ├── alerts.ts
    │   ├── responses.ts
    │   ├── confirmedDonors.ts
    │   └── dashboard.ts
    ├── contexts/
    │   ├── AuthContext.tsx
    │   └── WebSocketContext.tsx
    ├── hooks/
    │   ├── useAuth.ts
    │   ├── useWebSocket.ts
    │   ├── useDonors.ts
    │   ├── useHospitals.ts
    │   ├── useInventory.ts
    │   ├── useDonations.ts
    │   ├── useRequests.ts
    │   ├── useCamps.ts
    │   ├── useMatch.ts
    │   ├── useAlerts.ts
    │   ├── useResponses.ts
    │   ├── useConfirmedDonors.ts
    │   └── useDashboard.ts
    ├── components/
    │   ├── layout/
    │   │   ├── AppLayout.tsx
    │   │   ├── Navbar.tsx
    │   │   ├── Sidebar.tsx
    │   │   └── Footer.tsx
    │   ├── common/
    │   │   ├── ProtectedRoute.tsx
    │   │   ├── BloodGroupBadge.tsx
    │   │   ├── StatusBadge.tsx
    │   │   ├── DonationStatusBadge.tsx
    │   │   ├── DataTable.tsx
    │   │   ├── SearchFilter.tsx
    │   │   ├── ConfirmDialog.tsx
    │   │   ├── LoadingSpinner.tsx
    │   │   ├── EmptyState.tsx
    │   │   └── StatCard.tsx
    │   ├── charts/
    │   │   ├── BloodGroupPieChart.tsx
    │   │   ├── DonationTrendChart.tsx
    │   │   ├── RequestTrendChart.tsx
    │   │   └── EmergencyStatsChart.tsx
    │   ├── alerts/
    │   │   ├── AlertBanner.tsx
    │   │   ├── EmergencyAlertCard.tsx
    │   │   └── DonorResponseButtons.tsx
    │   └── forms/
    │       ├── DonorForm.tsx
    │       ├── HospitalForm.tsx
    │       ├── DonationForm.tsx
    │       ├── RequestForm.tsx
    │       ├── EmergencyRequestForm.tsx
    │       └── CampForm.tsx
    ├── pages/
    │   ├── auth/
    │   │   ├── LoginPage.tsx
    │   │   └── RegisterPage.tsx
    │   ├── donor/
    │   │   ├── DonorDashboard.tsx
    │   │   ├── DonorProfile.tsx
    │   │   ├── MyDonations.tsx
    │   │   ├── EmergencyAlerts.tsx
    │   │   └── DonationStatus.tsx
    │   ├── hospital/
    │   │   ├── HospitalDashboard.tsx
    │   │   ├── HospitalProfile.tsx
    │   │   ├── MyRequests.tsx
    │   │   ├── CreateEmergencyRequest.tsx
    │   │   └── ConfirmedDonors.tsx
    │   ├── admin/
    │   │   ├── AdminDashboard.tsx
    │   │   ├── ManageDonors.tsx
    │   │   ├── ManageHospitals.tsx
    │   │   ├── ManageInventory.tsx
    │   │   ├── ManageDonations.tsx
    │   │   ├── ManageRequests.tsx
    │   │   ├── ManageCamps.tsx
    │   │   ├── EmergencyAlerts.tsx
    │   │   └── Reports.tsx
    │   └── shared/
    │       ├── UpcomingCamps.tsx
    │       ├── CampDetail.tsx
    │       ├── BloodInventory.tsx
    │       └── NotFound.tsx
    └── types/
        └── index.ts
```

---

## Frontend Routes

| Path | Page | Access |
|------|------|--------|
| /login | LoginPage | Public |
| /register | RegisterPage | Public |
| /donor/dashboard | DonorDashboard | Donor |
| /donor/profile | DonorProfile | Donor |
| /donor/donations | MyDonations | Donor |
| /donor/emergency-alerts | EmergencyAlerts | Donor |
| /donor/donation-status | DonationStatus | Donor |
| /hospital/dashboard | HospitalDashboard | Hospital |
| /hospital/profile | HospitalProfile | Hospital |
| /hospital/requests | MyRequests | Hospital |
| /hospital/emergency-request | CreateEmergencyRequest | Hospital |
| /hospital/confirmed-donors/:id | ConfirmedDonors | Hospital |
| /admin/dashboard | AdminDashboard | Admin |
| /admin/donors | ManageDonors | Admin |
| /admin/hospitals | ManageHospitals | Admin |
| /admin/inventory | ManageInventory | Admin |
| /admin/donations | ManageDonations | Admin |
| /admin/requests | ManageRequests | Admin |
| /admin/camps | ManageCamps | Admin |
| /admin/emergency-alerts | EmergencyAlerts | Admin |
| /admin/reports | Reports | Admin |
| /camps | UpcomingCamps | All authenticated |
| /camps/:id | CampDetail | All authenticated |
| /inventory | BloodInventory | All authenticated |
| * | NotFound | Public |

---

## Key Design Decisions

1. **Native installs only**: PostgreSQL directly on host. FastAPI via uvicorn. Vite dev server. No containers.
2. **Async throughout**: FastAPI async + SQLAlchemy 2.0 async + asyncpg driver.
3. **Separation of concerns**: Routers (HTTP) → Services (business logic) → Models (DB mapping).
4. **JWT dual-token**: Access token (15 min) + Refresh token (7 days).
5. **AI Blood Match**: Matches donors by blood group compatibility + geographic proximity (Haversine) + availability + recency of last donation. Returns top 20 ranked donors.
6. **Donation Status State Machine**: `pending → on_the_way → completed` with `rejected` as terminal state.
7. **Confirmed Donors table**: Tracks donors who accepted emergency alerts and were confirmed, with their real-time status.
8. **Emergency Alert Pipeline**: Match → SMS/WebSocket → Accept/Decline → Confirm → On the Way → Completed.
9. **Donor Eligibility**: Auto-calculated (90-day cooldown).
10. **Blood inventory is event-sourced**: Credited on donation completion, debited on request fulfillment.
11. **Real-time WebSocket**: Donors receive instant emergency alerts; hospitals see live response updates.
12. **Tailwind CSS**: Utility-first responsive design.
13. **Recharts**: Dashboard analytics (pie, bar, line charts).
