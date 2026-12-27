"""
Market - Authentication script of the proxy
Registers a customer at the first request, and adds its credentials (HTTP Basic) to every request. Three other customers
are registered before it: the database of the API already contains carts and contacts with the ids that the first three
customers receive (5, 6 and 7), so most operations on the cart always fail for them (see the README). The session cookie of
the API is kept by the proxy and not shown to the tools: it only avoids checking the password at each request, which is
slow. If the session expires, or passes to another user (POST /register signs in the new customer), the API reads the
credentials again, so the requests are always made by the customer of the proxy
"""
import base64

import requests
from mitmproxy import ctx

REGISTER_URL = "http://localhost:8080/register"
CUSTOMER = {"email": "restgym-proxy@restgym.com", "password": "Password123", "name": "RESTgym", "phone": "+39 0451234567", "address": "Verona"}
CUSTOMERS_BEFORE = [{**CUSTOMER, "email": f"restgym-{number}@restgym.com"} for number in (1, 2, 3)]
AUTHORIZATION = "Basic " + base64.b64encode(f"{CUSTOMER['email']}:{CUSTOMER['password']}".encode()).decode()
SESSION_COOKIE = "JSESSIONID"


class Authenticate:
    def __init__(self):
        self.registered = False
        self.session = None

    def register(self):
        try:
            for customer in [*CUSTOMERS_BEFORE, CUSTOMER]:
                response = requests.post(REGISTER_URL, json=customer, timeout=30)
            self.registered = response.status_code == 201
            ctx.log.info(f"[AUTH] Registration of the customer of the proxy: {response.status_code}")
        except requests.RequestException as e:
            ctx.log.warn(f"[AUTH] Registration failed: {e}")

    def request(self, flow):
        if not self.registered:
            self.register()
        flow.request.headers["Authorization"] = AUTHORIZATION
        flow.request.headers.pop("Cookie", None)
        if self.session:
            flow.request.headers["Cookie"] = f"{SESSION_COOKIE}={self.session}"

    def response(self, flow):
        if SESSION_COOKIE in flow.response.cookies:
            self.session = flow.response.cookies[SESSION_COOKIE][0]
        flow.response.headers.pop("Set-Cookie", None)


addons = [Authenticate()]
