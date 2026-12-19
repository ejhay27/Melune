from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from urllib.parse import urlencode

USERNAME = "Account.Demo"
PASSWORD = "not a real password: three glass umbrellas."


@override_settings(ALLOWED_HOSTS=["testserver", "localhost"])
class AccountFlow(TestCase):
    def browser(self):
        return Client(enforce_csrf_checks=True)

    def post(self, browser, route, fields=None):
        bootstrap = browser.get("/v1/csrf")
        self.assertEqual(bootstrap.status_code, 200)
        csrf = browser.cookies[settings.CSRF_COOKIE_NAME].value
        return browser.post(
            route, data=urlencode(fields or {}), HTTP_X_CSRFTOKEN=csrf,
            content_type="application/x-www-form-urlencoded",
        )

    def register(self, browser, username=USERNAME, password=PASSWORD):
        return self.post(browser, "/v1/register", {"username": username, "password": password})

    def test_complete_two_device_flow_and_reinstall(self):
        first = self.browser()
        self.assertEqual(first.get("/v1/session").status_code, 401)
        registration = self.register(first)
        self.assertEqual(registration.status_code, 201)
        self.assertEqual(registration.json(), {"username": "account.demo"})
        cookie = registration.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Strict")
        self.assertEqual(int(cookie["max-age"]), settings.SESSION_COOKIE_AGE)
        user = get_user_model().objects.get(username="account.demo")
        self.assertEqual(user.email, "")
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))
        reopened = self.browser()
        reopened.cookies[settings.SESSION_COOKIE_NAME] = cookie.value
        self.assertEqual(reopened.get("/v1/session").json(), {"username": "account.demo"})
        second = self.browser()
        self.assertEqual(second.get("/v1/session").status_code, 401)
        self.assertEqual(self.post(second, "/v1/login", {
            "username": "ACCOUNT.DEMO", "password": PASSWORD,
        }).status_code, 200)
        self.assertEqual(self.post(second, "/v1/logout").status_code, 200)
        self.assertEqual(second.get("/v1/session").status_code, 401)
        self.assertEqual(first.get("/v1/session").status_code, 200)
        reinstalled = self.browser()
        self.assertEqual(reinstalled.get("/v1/session").status_code, 401)
        self.assertEqual(self.post(reinstalled, "/v1/login", {
            "username": USERNAME, "password": PASSWORD,
        }).status_code, 200)

    def test_logout_revokes_current_server_session(self):
        browser = self.browser()
        self.assertEqual(self.register(browser).status_code, 201)
        key = browser.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertEqual(self.post(browser, "/v1/logout").status_code, 200)
        stale = self.browser()
        stale.cookies[settings.SESSION_COOKIE_NAME] = key
        self.assertEqual(stale.get("/v1/session").status_code, 401)

    def test_csrf_rejects_missing_header_on_state_changes(self):
        browser = self.browser()
        for route in ("/v1/register", "/v1/login", "/v1/logout"):
            self.assertEqual(browser.post(route).status_code, 403)
            self.assertEqual(browser.get(route).status_code, 405)
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_password_validation_username_normalization_and_duplicate(self):
        first = self.browser()
        self.assertEqual(self.register(first, password="12345").json(), {
            "error": "password_does_not_meet_requirements",
        })
        self.assertEqual(self.register(first).status_code, 201)
        self.assertEqual(self.register(self.browser(), "ACCOUNT.DEMO").status_code, 400)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_generic_login_error_and_non_cached_account_responses(self):
        browser = self.browser()
        self.assertEqual(self.register(browser).status_code, 201)
        new_browser = self.browser()
        wrong = self.post(new_browser, "/v1/login", {"username": USERNAME, "password": "wrong"})
        absent = self.post(new_browser, "/v1/login", {"username": "absent", "password": "wrong"})
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(wrong.json(), absent.json())
        self.assertIn("no-store", wrong["Cache-Control"])
        self.assertIn("no-store", browser.get("/v1/session")["Cache-Control"])

    def test_remote_address_and_unexpected_host_rejected(self):
        browser = self.browser()
        self.assertEqual(browser.get("/v1/csrf", REMOTE_ADDR="192.0.2.3").status_code, 403)
        self.assertEqual(browser.get("/v1/csrf", HTTP_HOST="untrusted.invalid").status_code, 400)
