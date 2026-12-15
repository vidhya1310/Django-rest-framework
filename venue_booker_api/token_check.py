from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "asha_organiser"
PASSWORD = "SET_PASSWORD_HERE"  # Enter your own local test password.

def post_form(url, values):
    request = Request(url, data=urlencode(values).encode(), method="POST")
    try:
        with urlopen(request) as response:
            return response.status, response.read().decode()
    except HTTPError as error:
        return error.code, error.read().decode()

code, body = post_form(f"{BASE_URL}/api/token/", {
    "username": USERNAME, "password": PASSWORD
})
print("Token endpoint:", code, body)
if code == 200:
    token = json.loads(body)["token"]
    for auth_value in [f"Token {token}", "Token wrong-token"]:
        req = Request(f"{BASE_URL}/api/v1/venues/")
        req.add_header("Authorization", auth_value)
        try:
            with urlopen(req) as response:
                print("Venue API:", response.status)
        except HTTPError as error:
            print("Venue API:", error.code)
