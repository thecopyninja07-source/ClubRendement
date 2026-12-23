# Club Rendement+ — Real Estate Investment Platform (Tunisia)

Club Rendement+ is a Django web application for a Tunisian real estate investment advisory.
It gives future investors a public website, an investor sign-up funnel, a blog, and a
real-time admin dashboard that shows new investors as they register.

This project was built as my end-of-studies project (PFE, *Projet de Fin d'Études*).

---

## Table of contents

1. [Screenshots](#screenshots)
2. [Features](#features)
3. [Tech stack](#tech-stack)
4. [Project structure](#project-structure)
5. [Requirements](#requirements)
6. [Run it locally](#run-it-locally)
7. [Environment variables](#environment-variables)
8. [Pages and URLs](#pages-and-urls)
9. [Admin dashboard](#admin-dashboard)
10. [Tailwind CSS (optional)](#tailwind-css-optional)
11. [Troubleshooting](#troubleshooting)
12. [Known limits and next steps](#known-limits-and-next-steps)
13. [Author](#author)

---

## Screenshots

These screenshots come from the local development server. They use demo data, not real investor data.

### Home page

![Home page with hero and key figures](docs/screenshots/01-home.png)

### Investor sign-up form

![Investor registration form](docs/screenshots/02-register.png)

### Real-time admin dashboard

![Admin dashboard with live investor counter, table and quick actions](docs/screenshots/03-admin-dashboard.png)

### Journal (blog)

![Journal page with latest articles and guides](docs/screenshots/04-journal.png)

---

## Features

### Public website
- **Home page** (`/`): landing page with the investor problem/solution pitch, the 3-step
  method (Diagnostic, Analyse, Action), and the latest 3 published blog articles.
- **Our approach** (`/notre-approche/`): how the advisory process works.
- **Community** (`/communaute/`): community page with partner logos and testimonials.
- **Journal / Blog** (`/journal/`): list of published articles, with search and category
  filter, plus an article detail page and a glossary of investment terms.
- **Investor sign-up** (`/register/`): a full form (personal information, country,
  years abroad, investment type, budget, property preference, desired zone, profile photo).
  The form validates unique email and unique phone number.

### Investor funnel
1. The visitor sends the registration form.
2. The app creates a Django user and an `InvestorProfile`.
3. The visitor is redirected to a Calendly scheduling page. The page builds a pre-filled
   Calendly link (name, email, investor ID, budget, type, zone, country, phone).
4. The confirmation page (`/register/success/<investor_id>/`) moves the investor forward
   in the pipeline (`meeting_scheduled`, appointment `confirmed`).

### Admin dashboard (real time)
- Custom admin home page with a live counter of investors and a table of the latest 5.
- Django Channels sends a WebSocket message (`ws/admin/dashboard/`) when a new investor
  registers. The dashboard adds the row, updates the counter, shows a toast notification,
  and can play a sound.
- Each admin sees dates in **their own timezone**: the browser sends its timezone, the
  server converts UTC to that timezone.
- Custom Grappelli-based admin, quick links to Accounts / Blog, and a custom post editor
  for the blog (title, excerpt, content, category, cover image, media, status, emotion).

### Data pipeline
`InvestorProfile` follows an 8-step pipeline: `profile_received`, `to_contact`,
`meeting_scheduled`, `diagnosis_done`, `proposal_sent`, `negotiation`, `completed`, `lost`,
with a priority field (low, normal, high).

---

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Python, Django 5.2 |
| Real time | Django Channels 4, Daphne, ASGI |
| Database | SQLite (default, easy local setup) |
| Admin UI | django-admin + Grappelli |
| Styling | Tailwind CSS via django-tailwind (Canal+ inspired theme: black, white, red) |
| Images | Pillow |
| Dev reload | django-browser-reload |
| Config | python-dotenv |

---

## Project structure

```
ClubRendement+/
├── config/                 # Django project configuration
│   ├── settings.py         # Apps, database, static, channels, env settings
│   ├── urls.py             # Root URL routes
│   └── asgi.py             # HTTP + WebSocket routing
├── accounts/               # Investors app
│   ├── models.py           # InvestorProfile (preferences, pipeline, Calendly fields)
│   ├── forms.py            # InvestorRegistrationForm (creates User + Profile)
│   ├── views.py            # Registration, Calendly page, success page, home view
│   ├── consumers.py        # WebSocket consumer for public investor count
│   └── signals.py          # Signals for investor events
├── blog/                   # Journal app
│   ├── models.py           # Article, Category, ArticleMedia, GlossaryEntry
│   ├── views.py            # Journal list, article detail, glossary
│   ├── admin.py            # Custom article editor in admin
│   └── templates/blog/     # Blog templates
├── dashboard/              # Real-time admin dashboard
│   ├── consumers.py        # AdminDashboardConsumer (stats, recent investors, timezone)
│   ├── signals.py          # Pushes a notification on new InvestorProfile
│   └── templates/admin/    # Custom admin index
├── templates/              # Public templates (home, approach, community, register...)
├── theme/                  # Tailwind app (config + compiled CSS)
│   └── static_src/         # Tailwind npm project
├── static/                 # Extra static files (images, admin CSS/JS)
├── staticfiles/            # Collected static files (generated, not in git)
├── media/                  # User uploads: photos, covers (generated, not in git)
├── manage.py
├── requirements.txt
└── .env.example
```

---

## Requirements

- **Python 3.11 or newer** (tested on Python 3.14)
- **Node.js + npm** — only if you want to rebuild the Tailwind CSS.
  The compiled CSS is already in the repository, so npm is not needed to run the app.

---

## Run it locally

The steps below work on Windows, macOS and Linux.

### 1. Get the code

```bash
git clone <your-repo-url>
cd ClubRendement+
```

### 2. Create a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Git Bash)**

```bash
python -m venv venv
source venv/Scripts/activate
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Optional: create your local `.env`

```bash
cp .env.example .env
```

The project runs with the default values even if you skip this step.
See [Environment variables](#environment-variables).

### 5. Create the database

```bash
python manage.py migrate
```

This creates `db.sqlite3`. Migrations for `accounts` and `blog` are included in the repo.

### 6. Create an admin account

```bash
python manage.py createsuperuser
```

Type an email, a username and a password. The admin dashboard needs a staff account.

### 7. Start the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/**

> Tip: to test the real-time dashboard, open the admin in two browser windows.
> Register a new investor in one window and watch the admin home page update in the other.

### 8. Stop the server

Press `Ctrl+C` in the terminal.

---

## Environment variables

All variables are optional. Defaults are in `config/settings.py`.

| Variable | Default | What it does |
|---|---|---|
| `DJANGO_SECRET_KEY` | dev key in `settings.py` | Django secret key. **Change it for production.** |
| `DJANGO_DEBUG` | `True` | `True` for local development, `False` for production. |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost` | Comma-separated hosts Django may serve. |
| `NPM_BIN_PATH` | Windows npm path | Path to npm. Only used when rebuilding Tailwind CSS. |

A ready-to-edit template is in `.env.example`. The `.env` file is ignored by git.

---

## Pages and URLs

| URL | Name | Description |
|---|---|---|
| `/` | `home` | Landing page + latest blog articles |
| `/notre-approche/` | `notre_approche` | Approach page |
| `/communaute/` | `communaute` | Community page |
| `/journal/` | `blog:journal_list` | Blog list, with `?q=` search and `?category=` filter |
| `/journal/article/<slug>/` | `blog:article_detail` | Article detail |
| `/journal/glossaire/` | `blog:glossary_list` | Investment glossary |
| `/register/` | `register_investor` | Investor sign-up form |
| `/register/calendly/<investor_id>/` | `calendly_scheduling` | Calendly scheduling page |
| `/register/success/<investor_id>/` | `registration_success` | Confirmation page |
| `/accounts/generate-calendly/<investor_id>/` | `generate_calendly` | JSON API for staff |
| `/admin/` | — | Django admin + live dashboard |
| `/grappelli/` | — | Grappelli admin assets |

---

## Admin dashboard

1. Run the server and open **http://127.0.0.1:8000/admin/**.
2. Log in with your superuser account.
3. The admin home page shows:
   - a live counter of investors,
   - the 5 most recent investors with budget, status and local time,
   - quick buttons to Accounts, Blog admin and *Create Post*.
4. Register an investor from `/register/` in another window. The dashboard receives a
   WebSocket event, adds the new row, and shows a notification toast.
5. Click the sound button to enable the notification sound (browsers need one click first).

The WebSocket endpoint is `ws/admin/dashboard/`. The channel layer is in-memory, which is
fine for local development and for a single server process.

---

## Tailwind CSS (optional)

The compiled CSS is committed at `theme/static/css/dist/styles.css`. You only need npm when
you change templates or Tailwind classes.

```bash
cd theme/static_src
npm install
npm run dev      # watch mode while you work
npm run build    # one-time minified build for production
```

If npm is not on your PATH, set `NPM_BIN_PATH` in your `.env` file.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `No module named django` | Activate the virtual environment, then run `pip install -r requirements.txt`. |
| `no such table` error in the browser | Run `python manage.py migrate`. |
| Dashboard counter stays at 0 | Check that the server was started with `runserver` (Channels/Daphne) and that you are logged in as staff. |
| `Invalid HTTP_HOST header` | Add your host to `DJANGO_ALLOWED_HOSTS` in `.env`. |
| Styles look broken | Run `python manage.py collectstatic` or rebuild Tailwind (see above). |
| `Database is locked` on Windows | Close other terminals that hold `db.sqlite3`, then retry. |

---

## Known limits and next steps

- Calendly is integrated by link only. A real webhook that confirms appointments is not done yet.
- The Calendly account name is set in `accounts/views.py` (`calendly_base_url`). Change it to your
  own Calendly link before any real use.
- The channel layer is in-memory. For production, use Redis and run Daphne behind a
  reverse proxy.
- `DEBUG=True` and the default key are for local work only. Set them from `.env` before deploying.
- The calendar/meeting management system was left unfinished (see the commit history).
- The home page videos are in `media/videos/` and are not tracked in git (`media/` is ignored).
  Add your own video files there to see the video section on the home page.
- The screenshots in this README use demo data, not real investor data.
- No automated test suite yet. `accounts/tests.py` and `dashboard/tests.py` are empty.

---

## Author

**Bahri Mohamed Chadhi**
GitHub: [@thecopyninja07-source](https://github.com/thecopyninja07-source)
LinkedIn: [Bahri Mohamed Chadhi](https://www.linkedin.com/in/bahri-mohamed-chadhi/)
Email: chadibahri44@gmail.com
