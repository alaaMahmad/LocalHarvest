# LocalHarvest Palestine | حصادنا المحلي

<img src="core/static/images/logo.png" alt="LocalHarvest Logo" width="120">

**A community platform connecting local farmers, households, and agricultural volunteers in Palestine.**

LocalHarvest is an academic Django web project with an Arabic, right-to-left interface. Customers can discover local produce and reserve it for pickup, while farmers can publish their farms, offer produce, and create agricultural help opportunities. Administrators review farms and moderate platform content.

The reservation workflow uses **cash on pickup**. Agricultural opportunities support **volunteer work** and **symbolic rewards**.

## 🌐 Live Demo

[**Visit LocalHarvest Palestine**](http://3.71.114.227/)

## Project visuals

## Screenshot

![LocalHarvest Home Page](core/static/images/home.jpeg)

_Actual artwork used by the homepage (`core/static/images/home_image.png`). The logo above and this artwork are project assets, not screenshots of the running interface. This documentation package includes no interface screenshots._

## Features

### Accounts and profiles

- Register an account, sign in using a username or email, and sign out.
- Store user roles in a `UserProfile` linked to Django's built-in `User` model.
- Edit username, email, phone number, and location.
- Display validation feedback and Django messages in the Arabic interface.

### Produce and reservations

- Browse active produce and search by produce or farm name.
- Filter produce by category, governorate, and season.
- View produce details and approved farm profiles.
- Add produce to a session-based cart, with quantity and availability checks.
- Reserve products from **one farm per order**, providing a pickup date, optional pickup time, pickup location, and notes.
- Recalculate totals from current database prices and reduce stock during transactional checkout.
- View personal reservations; farmers can filter their orders and update their status.

Order progression:

```text
pending -> confirmed -> ready_for_pickup -> completed
    |           |
    +-----------+-> cancelled
```

### Farms and farmer dashboard

- Create farm profiles with a description, address, governorate, area, and optional image.
- Submit new farms for administrator approval.
- Add produce to an owned, approved farm, including price, unit, quantity, season, and optional harvest date/image.
- View owned farms, produce, opportunities, order counts, and accepted volunteer counts.
- Delete eligible records; some deletion actions are blocked when related orders or applications exist.

### Agricultural opportunities

- Browse open opportunities and filter by type or governorate.
- View dates, start times, duration, capacity, location, and optional reward amounts.
- Publish opportunities for an owned, approved farm.
- Apply with an optional note, with duplicate-application and available-slot checks.
- Track submitted applications on the My Participation page.

### Administration and contact

- Use a custom administrator dashboard to review pending farms, approve farms, and inspect platform counts and management lists.
- Manage eligible farms, produce, opportunities, and customer/farmer accounts through the available moderation actions.
- Access Django's built-in admin for registered models, including farms and produce.
- Submit contact messages, which are saved in the database and can also be sent by email when SMTP settings are configured.

### Optional external integrations

- **Google Gemini:** generate Arabic farm, produce, and opportunity descriptions; match produce to an existing category or suggest a new category.
- **Wikimedia Commons:** search for farm/produce images and retain attribution/source information when using selected images.
- **Frontend CDNs:** Bootstrap RTL, Bootstrap Icons, and the Cairo font.

Gemini requires a configured API key and an accessible model. The AI service does not implement a local text-generation fallback. Basic browsing and reservations do not require AI calls. Commons image search and CDN assets require internet access.

## User roles

| Role                        | Main workflow                                                                                |
| --------------------------- | -------------------------------------------------------------------------------------------- |
| Visitor                     | Browse produce, approved farms, and opportunities; view About and Contact pages.             |
| Customer / community member | Use an account, reserve produce, view orders, and apply to opportunities.                    |
| Farmer                      | Submit farms, add produce to approved farms, publish opportunities, and manage owned orders. |
| Administrator               | Approve farms, view platform statistics, and perform available moderation actions.           |

Custom administrator views recognize a Django superuser or a profile with the `admin` role. Farmer publishing checks use farm approval; the profile's `is_approved_farmer` field is not the approval gate for these views.

## Technology stack

| Layer          | Implementation                                                               |
| -------------- | ---------------------------------------------------------------------------- |
| Backend        | Python, Django 5.2.18, Django ORM, authentication, sessions, forms, messages |
| Database       | SQLite, as configured in the source                                          |
| Frontend       | Django templates, HTML, CSS, Bootstrap 5 RTL, JavaScript / Fetch             |
| Image handling | Pillow and Django `ImageField`                                               |
| Configuration  | `python-dotenv`, environment variables                                       |
| AI             | Google Gemini through `google-genai`                                         |
| Image search   | Wikimedia Commons API through Python's standard-library HTTP tools           |

Install the exact dependencies from `requirements.txt`. It pins Django, Pillow, python-dotenv, google-genai, WhiteNoise, asgiref, sqlparse, and tzdata. WhiteNoise is listed as a dependency but is not configured as middleware in the reviewed source. PostgreSQL is not configured in this version.

## Project structure

```text
LocalHarvest/
|-- manage.py
|-- requirements.txt
|-- .env.example
|-- LocalHarvest/             # Settings, root URLs, WSGI and ASGI
|-- accounts/                 # Registration, login, profiles and roles
|-- core/                     # Home, About, Contact, shared templates/assets
|   |-- templates/
|   `-- static/
|-- farms/                    # Farms, produce, dashboards, AI and image search
|-- orders/                   # Session cart, checkout, reservations and status
|-- opportunities/            # Agricultural opportunities and applications
|-- media/                    # Runtime uploads; excluded from Git
|-- db.sqlite3                # Local database; excluded from Git
`-- docs/images/              # Images included with this README
```

Each domain app includes its models, views, URLs, templates, and migrations. The `Notification` model exists in `core`, but this version does not provide a dedicated notification interface.

## Local setup

Run commands from the directory containing `manage.py`. Use a current Python version compatible with the pinned dependencies. Python 3.14 was used for the local homepage smoke check of this source snapshot. Create your own virtual environment rather than reusing the `venv` directory included in an archive.

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The archived `.gitignore` excludes `venv/`; add `.venv/` if you use the environment name above.

### 2. Create a private `.env` file

Create `.env` next to `manage.py`. Use the following as a minimal template; replace the placeholder key before starting Django:

```dotenv
SECRET_KEY=replace-with-a-new-random-local-secret
DEBUG=False
ALLOWED_HOSTS=127.0.0.1,localhost
```

Generate a random key locally and paste it into `.env`:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Do not publish the generated key or commit `.env`. The application loads `.env` from the project root. Existing system environment variables take precedence over values in that file.

`DEBUG=False` works for the application's page responses and can remain your local setting. Django's normal development static-file handling requires `DEBUG=True`; this also enables development media serving in the project's URL configuration. If you need that local behavior, change the value to `DEBUG=True` on your own computer only. Never enable debug output on a public server.

To keep `DEBUG=False` while serving static assets for a local preview, use:

```bash
python manage.py runserver --insecure
```

`--insecure` serves development static files, not uploaded media. With `DEBUG=False`, media needs a separately configured server; it is not served by the supplied URL configuration. This command is for local development only.

### 3. Apply database migrations

```bash
python manage.py migrate
```

For a fresh checkout, this creates the SQLite database and application tables. Run migrations after pulling changes that include new migration files. Do not routinely generate new migrations merely to start an existing checkout.

### 4. Create an administrator

```bash
python manage.py createsuperuser
```

Use this account for Django admin and the custom administrator dashboard. No sample credentials are included in this README.

### 5. Start the application

```bash
python manage.py runserver
```

Open [the local homepage](http://127.0.0.1:8000/). If you chose to retain `DEBUG=False` and need development static assets, use the `--insecure` variant described above.

## Optional configuration

### Gemini assistance

Add your own values to `.env` only if you want the AI features:

```dotenv
GEMINI_API_KEY=your-own-api-key
GEMINI_MODEL=your-accessible-model-id
```

Set `GEMINI_MODEL` explicitly to a model available to your account. The model string in the source is a configuration default, not a guarantee of provider availability. Keep keys on the Django server. AI calls may consume provider quota; ordinary form entry remains available without generated text.

### Contact email

For SMTP delivery, configure:

```dotenv
EMAIL_HOST=your-smtp-host
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your-smtp-username
EMAIL_HOST_PASSWORD=your-smtp-password
DEFAULT_FROM_EMAIL=sender@example.com
CONTACT_EMAIL=admin@example.com
```

These are placeholders. Use settings supplied by your mail provider; do not enable TLS and SSL together. If `CONTACT_EMAIL` is unset, the contact view still saves the message and reports that administrator email is not configured.

## Main pages

| URL                                | Purpose                           |
| ---------------------------------- | --------------------------------- |
| `/`                                | Homepage                          |
| `/about/`                          | About the project                 |
| `/contact/`                        | Contact form                      |
| `/accounts/register/`              | Registration                      |
| `/accounts/login/`                 | Sign in                           |
| `/accounts/profile/edit/`          | Edit the signed-in user's profile |
| `/farms/produces/`                 | Produce catalogue                 |
| `/farms/dashboard/`                | Farmer dashboard                  |
| `/farms/admin-dashboard/`          | Custom administrator dashboard    |
| `/orders/cart/`                    | Cart and checkout                 |
| `/orders/my-orders/`               | Personal reservations             |
| `/orders/farmer-orders/`           | Farmer order management           |
| `/opportunities/`                  | Agricultural opportunities        |
| `/opportunities/my-participation/` | Personal applications             |
| `/admin/`                          | Django admin                      |

## Suggested demonstration flow

1. Create a superuser and register separate farmer and customer accounts.
2. Sign in as the farmer and submit a farm.
3. Sign in as the administrator and approve that farm.
4. Return to the farmer account and add produce and an opportunity.
5. Sign in as the customer, browse produce, add an available quantity to the cart, and submit pickup details.
6. Use the farmer's orders page to move the reservation through its supported statuses.
7. Use the customer account to apply to an open opportunity and inspect My Participation.

## Verification and troubleshooting

Run Django's configuration checks:

```bash
python manage.py check
python manage.py showmigrations
```

The snapshot's `tests.py` files are placeholders, so `python manage.py test` is not evidence of functional coverage. The homepage was smoke-tested with `DEBUG=False`, a nonempty test secret, and migrations applied to an extracted database copy; it returned HTTP 200. Email, Gemini, and Commons integrations were not exercised in that check.

| Symptom                                               | What to check                                                                                                                                     |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `No module named 'google'`                            | Activate the intended environment and install `requirements.txt`; this source imports `from google import genai` and needs `google-genai`.        |
| HTTP 500 / `The SECRET_KEY setting must not be empty` | Create `.env` beside `manage.py` and set a nonempty `SECRET_KEY`. Restart Django. Check that an empty system variable is not overriding the file. |
| Missing database tables or unapplied migrations       | Run `python manage.py migrate` in the intended project/environment.                                                                               |
| `DisallowedHost`                                      | Add the hostname you actually use to `ALLOWED_HOSTS`, without a URL scheme or port.                                                               |
| Page appears without styling                          | Check static-file serving and CDN connectivity; use the local debug/static options above.                                                         |
| Uploaded images do not appear                         | Check that the files exist under `media/` and that media serving matches your debug/server setup.                                                 |
| AI generation fails                                   | Check the API key, accessible model ID, provider quota, and connectivity.                                                                         |

## Scope and remaining work

This README documents the supplied source archive. Later branch merges may change behavior.

- The reviewed version has no online payment, delivery service, review/rating interface, or interactive map implementation.
- Application status and attendance fields exist, but there is no dedicated farmer approval/attendance action in the reviewed opportunity routes.
- Public registration currently exposes every role choice, including `admin`; restrict privileged role assignment before public deployment.
- Cancelling an order updates its status but does not restore reserved stock in the reviewed view.
- The supplied setup uses SQLite and Django's development server. Production database, media/static hosting, and deployment configuration require separate work.

The images in this documentation are copied from the project's own static assets. Their original authorship and licensing were not established by the source archive. No contributor names or project license are asserted here.
