# Melune accounts: local development only

This isolated proof of concept uses the maintained Django 5.2 LTS authentication
and session modules and an on-disk SQLite database. It is not connected to the
Melune Android or iOS app, GitHub Releases, or any analytics/integration service.
It does not sync or collect library data. Leave guest playback and OTA available
whether or not the account service is reachable.

## Try it locally

Use Python 3.10–3.14. Run from this directory:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python dev_setup.py
python manage.py migrate --noinput
python manage.py check
python manage.py test -v 2
python smoke_http.py
python manage.py runserver 127.0.0.1:8090
```

Use throwaway credentials only. Do not start this development server on a public
interface, add a reverse proxy, or port-forward it. The service checks the socket
peer and Host and only accepts loopback. Loopback access by other programs on
the same host is still possible. The default development state is in ignored
`.dev-data/`; stop the server before removing that directory if resetting a
throwaway instance. The live smoke test uses a separate temporary database.

## Development protocol

| Route | Method | Purpose |
|---|---|---|
| `/v1/csrf` | GET | Set the CSRF cookie |
| `/v1/register` | POST | Create a username/password account and start a session |
| `/v1/login` | POST | Sign in on a fresh client |
| `/v1/session` | GET | Return the signed-in username, or 401 if signed out |
| `/v1/logout` | POST | Revoke the current session and clear its cookie |

The client keeps a cookie jar. For each POST, pass the CSRF cookie in the
`X-CSRFToken` header; the service can rotate it after sign-in. Register/login
accept only form-encoded `username` and `password` in the request body (never
in a URL); sign-out needs no credentials. Usernames are lowercase ASCII,
3–32 characters. Passwords must pass Django’s checks and be 15–128 characters.
The private session cookie is persistent, HttpOnly, Strict, and expires after
30 days of inactivity. Another client can independently sign in with the same
username and password, and signing out on one client revokes only that session.
No email or password recovery is included. Do not promise accounts will be
recoverable if the password is forgotten and every device is signed out.

## Before a real rollout

- Choose and authorize hosting controlled by Melune, with an HTTPS hostname, a
  production server configuration and secret manager, a persistent SQLite
  volume for a single-instance pilot, reviewed backups, restore, and monitoring.
  Review database concurrency and scaling before any public rollout.
- Require secure cookies and HTTPS, sanitize logs, disable request-body and
  credential/session header logging, add rate limits for account creation and
  sign-in, and review session revocation, account deletion, and recovery.
  Schedule expired-session cleanup. Follow the
  [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).
- Integrate Android against the authorized service only after review. Save just
  the session in encrypted app-private storage excluded from Android backup
  and transfer, not the password. Verify that restart preserves the session,
  reinstall requires sign-in, sign-out revokes it, network failure doesn't
  clear good local state, and offline playback and OTA don't require login.
- Decide what, if any, listening data should sync separately. Registration in
  this prototype never uploads preferences, listening history, or playlists.
