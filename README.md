# Kobo Supply

A full stack e-commerce web application built with Django, PostgreSQL and JavaScript, with user accounts, a shopping cart, Paystack payments and order tracking.

**Live demo:** https://kobo-store.onrender.com

> The demo runs on a free hosting plan, so the first load may take up to a minute to wake up. Payments run in Paystack **test mode**, so no real money is charged.

## Features

- Browse products, filter by category and search
- Product pages with similar product suggestions
- Shopping cart with quantity controls and item-count badge
- User registration, login and logout
- Checkout restricted to registered users
- Paystack payment integration: initialise, verify and webhook confirmation
- Stock management: validated at checkout and reduced after payment is verified
- My Orders page with order tracking
- Admin dashboard for managing products and orders
- Product images and responsive layout

## Tech Stack

- **Back end:** Python, Django, JSON APIs
- **Front end:** HTML, CSS, JavaScript (Fetch API, localStorage cart)
- **Database:** PostgreSQL (production), SQLite (local development)
- **Payments:** Paystack
- **Deployment:** Render, Gunicorn, WhiteNoise

## Run Locally

```bash
git clone https://github.com/akujiegreat6-afk/Kobo-store.git
cd Kobo-store
python -m venv venv
venv\Scripts\activate        # on Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000

### Environment variables (optional locally, needed in production)

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | `True` or `False` |
| `DATABASE_URL` | PostgreSQL connection URL |
| `PAYSTACK_SECRET_KEY` | Paystack secret key (use a test key) |

## What I Learned

Building this project taught me how the front end, back end and database work together, from designing models and API endpoints to handling payments securely and deploying a live application.

## Author

Akujieze Great Adimchukwunaobi: akujiegreat6@gmail.com
