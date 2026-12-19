# Venue Booker API — Release v2

## 1. Local setup (Windows CMD)

```bat
cd venue_booker_api
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## 2. Versioned Venue API

The old unversioned `/api/venues/` endpoint is intentionally removed. Other existing non-venue endpoints (such as `/api/token/`, `/api/cities/`, and `/api/feed/`) remain unversioned.

- `GET /api/v1/venues/` — standard venue fields; no `price_per_guest`.
- `GET /api/v2/venues/` — includes read-only `price_per_guest`, calculated as `price_per_day / capacity` and rounded to 2 decimal places.
- `GET /api/v3/venues/` — returns 404 because only `v1` and `v2` are allowed.

Venue endpoints require authentication. Obtain a token with `POST /api/token/` (username/password), then send `Authorization: Token YOUR_TOKEN` in Postman.

## 3. Error response format

DRF API exceptions are wrapped by `venues.exceptions.custom_exception_handler`:

```json
{
  "success": false,
  "status_code": 404,
  "errors": {"detail": "Not found."}
}
```

The real HTTP status code is retained. Non-DRF exceptions are not converted by this handler.

## 4. Enquiry API, email and Twilio

`POST /api/v1/enquiries/` is public and validates `venue_id`, `name`, `email`, `phone`, and `event_date`.

Example JSON:

```json
{
  "venue_id": 1,
  "name": "Test Guest",
  "email": "guest@example.com",
  "phone": "9876543210",
  "event_date": "2027-01-15"
}
```

Success: HTTP 201 with `{"success": true, "message": "Enquiry received"}`.
Invalid email: HTTP 400.

Email uses Django's console backend, so the confirmation email is printed in the runserver terminal. Twilio SMS is optional: set all four Twilio environment variables. **Set `TWILIO_TO_NUMBER` only to your own verified phone number on your Twilio trial account.** Never commit real credentials.

Windows CMD example (replace values locally; do not share them):

```bat
set TWILIO_ACCOUNT_SID=your_account_sid
set TWILIO_AUTH_TOKEN=your_auth_token
set TWILIO_FROM_NUMBER=your_twilio_number
set TWILIO_TO_NUMBER=your_own_verified_trial_number
```

## 5. PythonAnywhere deployment

Live deployment must be completed from your own PythonAnywhere account; this ZIP cannot log in or deploy on your behalf.

1. Push this project to your GitHub repository. Before pushing, activate the same project virtual environment and run `pip freeze > requirements.txt` so the deployed versions include `requests` and `twilio`.
2. Create a PythonAnywhere account and a Bash console. Clone your repository:
   `git clone YOUR_GITHUB_REPOSITORY_URL`
3. Enter the `venue_booker_api` folder and create/activate a virtual environment:
   `python3 -m venv ~/.virtualenvs/venuebooker`
   `source ~/.virtualenvs/venuebooker/bin/activate`
4. Install dependencies:
   `pip install -r requirements.txt`
5. In the PythonAnywhere Web tab, create a manual-config web app using the Python version matching your environment. Set the virtualenv path to `/home/YOUR_USERNAME/.virtualenvs/venuebooker`.
6. In the WSGI configuration file, point to the project's `config.wsgi` module. Add the project folder to `sys.path` and set `DJANGO_SETTINGS_MODULE` to `config.settings`.
7. Set environment variables in the WSGI file or a securely loaded environment file:
   - `DJANGO_SECRET_KEY` to a new secret
   - `DJANGO_DEBUG` to `0`
   - `DJANGO_ALLOWED_HOSTS` to `YOUR_USERNAME.pythonanywhere.com`
8. Run:
   `python manage.py migrate`
   `python manage.py createsuperuser`
   `python manage.py collectstatic --noinput`
9. In the Web tab, configure the static files mapping `/static/` to the project's `staticfiles` directory, then click **Reload**.
10. In Postman, test `POST /api/token/`; use the returned token for `GET /api/v1/venues/` (expect 200). Repeat without the token (expect 401), and request `/api/v3/venues/` (expect 404).

Do not use the deployed free account to test weather, GitHub, FastAPI, or Twilio outbound endpoints. PythonAnywhere free-account outbound network restrictions may block them.

## 6. Useful verification commands

```bat
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py test venues
python manage.py collectstatic --noinput
```

## Security notes

- Set `DJANGO_DEBUG=0` and a strong `DJANGO_SECRET_KEY` in production.
- Add only your real PythonAnywhere hostname to `DJANGO_ALLOWED_HOSTS`.
- Keep Twilio credentials and any other secrets out of GitHub.
