import ipaddress
import re

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_GET, require_POST


class LoopbackOnly:
    """Prevent direct non-loopback use; this is not a proxy deployment guard."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Validate Host without trusting reverse proxy headers.
        request.get_host()
        try:
            allowed = ipaddress.ip_address(request.META.get("REMOTE_ADDR", "")).is_loopback
        except ValueError:
            allowed = False
        if not allowed:
            return JsonResponse({"error": "loopback_only"}, status=403)
        return self.get_response(request)


def credentials(request):
    if request.content_type != "application/x-www-form-urlencoded":
        return None
    if set(request.POST) != {"username", "password"}:
        return None
    if any(len(request.POST.getlist(name)) != 1 for name in ("username", "password")):
        return None
    username = request.POST["username"].strip().lower()
    password = request.POST["password"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,31}", username):
        return None
    if not 1 <= len(password) <= 128:
        return None
    return username, password


def account_response(user, status=200):
    return JsonResponse({"username": user.get_username()}, status=status)


@never_cache
@require_GET
@ensure_csrf_cookie
def csrf(request):
    return JsonResponse({"ok": True})


@never_cache
@require_POST
@sensitive_post_parameters("password")
def register(request):
    value = credentials(request)
    if value is None:
        return JsonResponse({"error": "invalid_registration"}, status=400)
    username, password = value
    form = UserCreationForm(
        {"username": username, "password1": password, "password2": password}
    )
    if not form.is_valid():
        errors = form.errors.as_data()
        if "password2" in errors and "username" not in errors:
            return JsonResponse({"error": "password_does_not_meet_requirements"}, status=400)
        return JsonResponse({"error": "invalid_registration"}, status=400)
    try:
        with transaction.atomic():
            user = form.save()
    except IntegrityError:
        return JsonResponse({"error": "invalid_registration"}, status=400)
    login(request, user)
    return account_response(user, status=201)


@never_cache
@require_POST
@sensitive_post_parameters("password")
def sign_in(request):
    value = credentials(request)
    if value is not None:
        username, password = value
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return account_response(user)
    return JsonResponse({"error": "invalid_credentials"}, status=401)


@never_cache
@require_GET
def session(request):
    if not request.user.is_authenticated:
        return JsonResponse({"username": None}, status=401)
    return account_response(request.user)


@never_cache
@require_POST
def sign_out(request):
    logout(request)
    return JsonResponse({"username": None})
