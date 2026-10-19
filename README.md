# 🌿 LocalHarvest Palestine - حصادنا المحلي

A community web platform built with Python & Django to connect local farmers with households and community members across the West Bank. It facilitates local produce reservation (with cash on pickup) and enables community members to join voluntary or symbolically rewarded agricultural help opportunities.

---

## 🌟 Key Features

- **Authentication & Role-Based Access Control (RBAC):** Customized user model supporting three distinct roles:
  - **Customer / Community Member:** Browse products/opportunities, create reservations, apply for participation, and leave reviews.
  - **Farmer:** Create farm profiles, manage produce (CRUD), review orders, publish help opportunities, and manage applicants.
  - **Admin:** Platform moderation, farmer verification, content management, and system-wide statistics.
- **Smart Produce Booking Engine:** Reserve fresh local harvest, choose specific pickup locations and dates, with cash payment on pickup (No online payment / No instant delivery required in MVP).
- **Agricultural Opportunity Pathway:** Publish and apply for agricultural help tasks clearly separated into **Voluntary** or **Symbolic Reward** categories.
- **SmartHarvest Assistant (GenAI Integration):** Integrated Arabic AI assistant powered by **Google Gemini API** (with a keyword/rule-based fallback engine) to suggest titles, categories, marketing descriptions, tags, and task priorities for farmers.
- **Interactive Map Integration:** **Leaflet + OpenStreetMap** integration for farm pickup points and opportunity locations without external API key dependencies.
- **Farmer & Admin Dashboards:** Comprehensive dashboards for farmers to handle inventory/orders and for administrators to manage system integrity.

---

## 🛠️ Tech Stack

- **Backend:** Python 3.x, Django 5.x Framework, Django ORM, Django Authentication & Messages.
- **Database:** SQLite (Rapid Development) / PostgreSQL (Production).
- **Frontend:** HTML5, CSS3, Bootstrap 5 RTL, Vanilla JavaScript (Fetch/AJAX), Cairo Arabic Font.
- **External APIs:** Leaflet + OpenStreetMap API.
- **AI Engine:** Google Gemini API (`google-genai` / `google-generativeai`).

---
