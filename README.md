# Venue Booker API — Complete Project

Contains two applications:
- `venue_booker_api/`: Django + Django REST Framework
- `venue_fastapi/`: FastAPI price suggestion service

This is the final cumulative version of the supplied assignment. The early APIView CRUD stage is replaced by the later required ModelViewSet + routers implementation.

## Django setup (Windows CMD)

```cmd
cd venue_booker_api
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_venues
python manage.py runserver
```

Admin: http://127.0.0.1:8000/admin/  
API root: http://127.0.0.1:8000/api/  
Venues v1: http://127.0.0.1:8000/api/v1/venues/  
Venues v2: http://127.0.0.1:8000/api/v2/venues/

## FastAPI setup (second CMD window)

```cmd
cd venue_fastapi
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Docs: http://127.0.0.1:8001/docs

## Django endpoints

| Method | URL | Purpose |
|---|---|---|
| GET, POST | `/api/v1/venues/` | List/create |
| GET, PUT, PATCH, DELETE | `/api/v1/venues/<id>/` | Detail CRUD |
| GET | `/api/v2/venues/` | Includes read-only `price_per_guest` |
| GET | `/api/feed/` | Newest-first cursor feed |
| GET | `/api/cities/` | Public distinct city list |
| GET | `/api/venue-weather/<id>/` | Weather + outdoor suitability |
| GET | `/api/github/<username>/` | GitHub profile summary |
| GET | `/api/price-hint/<id>/` | Calls FastAPI service |
| POST | `/api/v1/enquiries/` | Validates enquiry, console email, optional Twilio |
| POST | `/api/token/` | Obtain authentication token |
| GET/POST | `/api-auth/` | DRF browsable API login |

The final assignment removes the old unversioned `/api/venues/` route. Version 3 is not allowed.

## Authentication

Default authentication order: Basic, Session, Token. APIs require login except `/api/cities/`. Send token as `Authorization: Token YOUR_TOKEN`. Venue owner can update their own venue; only admins can delete.

Create assignment users from Django shell (then set passwords in admin):
```python
from django.contrib.auth.models import User
User.objects.get_or_create(username="asha_organiser")
User.objects.get_or_create(username="bhavin_organiser")
```

## Filters and pagination

- Search: `/api/v1/venues/?search=Ahmedabad`
- Sort: `/api/v1/venues/?ordering=-capacity`
- Limit/offset: `/api/v1/venues/?limit=3&offset=3`
- Combined: `/api/v1/venues/?search=Ahmedabad&ordering=-capacity&limit=3&offset=3`
- Maximum limit is 20: `?limit=50`
- Feed: follow the `next` cursor URL returned by `/api/feed/`.

The assignment first configures global page-number pagination, then assigns limit/offset pagination directly to VenueViewSet. The viewset-specific setting wins for venues; the global page-number setting remains configured.

## Optional external APIs

Weather: copy `venue_booker_api/local_secrets.example.py` to `local_secrets.py` and add `OPENWEATHER_API_KEY`. The actual secrets file is git-ignored. Without a key, weather returns 503.

FastAPI price rule: ₹150 per guest + ₹5,000 for an outdoor venue. For 200 outdoor guests, suggested price is ₹35,000. Keep FastAPI running on port 8001.

Enquiry SMS: optional. Set environment variables `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, and `TWILIO_TO_NUMBER`. `TWILIO_TO_NUMBER` must be your own verified Twilio trial number. Email uses Django console backend and prints in the server terminal. Never commit keys or credentials.

## Tests

```cmd
python manage.py test
```

Test validation (capacity under 10, price <= 0), missing ids, anonymous access, owner restrictions, v2 output, and v3 rejection. FastAPI `/docs`: capacity 5 should return 422.

## GitHub push

```cmd
git init
git add .
git commit -m "Complete Venue Booker Django and FastAPI project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/venue_booker_api.git
git push -u origin main
```
If remote already exists, check with `git remote -v` rather than adding it again.
