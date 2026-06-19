# Admin Security Hardening — Setup & Testing

## ✅ Completed Setup

All five security measures are now in place:

1. **Hashed passwords** — Django's built-in PBKDF2-SHA256 (already in place; enforced).
2. **Email OTP 2FA** — 6-digit code sent to `abhishek.saini@harshwal.com`; valid for 5 min; 3 wrong attempts → re-login.
3. **Rate limiting** — `django-axes` locks IP+username after 5 failed password attempts for 1 hour.
4. **HTTPS hardening** — Settings for nginx reverse proxy (opt-in via `SECURE_HTTPS=true` in `.env`).
5. **Renamed admin URL** — Now at `/x7k9m2p4r1t8-secadmin/` (pulled from your `.env`).

**Database:** Axes tables created. Admin user ready.

---

## Testing the Flow

### Step 1: Start the dev server

```bash
cd hcllp
python manage.py runserver
```

### Step 2: Visit the login page

```
http://localhost:8000/x7k9m2p4r1t8-secadmin/login/
```

You should see the HCLLP Admin login form (same as before).

### Step 3: Enter credentials

- **Username:** `abhishek.saini`
- **Password:** `Abhishek.saini`

Click **Sign in**.

### Expected result:

- ✅ Page redirects to `/x7k9m2p4r1t8-secadmin/otp/`
- ✅ You see a 6-digit code entry form
- ✅ Message: "We've emailed a 6-digit verification code to a***k@harshwal.com."
- ✅ Check your **Outlook inbox** — email from `harshwal.com` (or configured EMAIL_HOST_USER) arrives with subject "Your HCLLP admin login code"

### Step 4: Enter the OTP

Extract the 6-digit code from the email (e.g., `123456`).

Enter it in the verification form. Click **Verify and sign in**.

### Expected result:

- ✅ Form accepts the code
- ✅ Redirects to `/x7k9m2p4r1t8-secadmin/` (dashboard)
- ✅ You are now logged in as `abhishek.saini`

---

## Testing Rate Limiting (optional)

1. Go back to login: `/x7k9m2p4r1t8-secadmin/login/`
2. Enter the username **5 times** with a wrong password
3. On the **6th attempt**, you should see the **"Account temporarily locked"** page

This is `django-axes` blocking further login attempts for 1 hour. Verify in the database:

```bash
python manage.py dbshell
# Then:
SELECT * FROM axes_accessattempt WHERE username='abhishek.saini';
```

To reset manually:

```bash
python manage.py axes_reset
```

---

## Production Deployment Notes

### 1. HTTPS & Secure Cookies

In your **production `.env`**, add:

```env
SECURE_HTTPS=true
ALLOWED_HOSTS=harshwal.com,www.harshwal.com
```

Ensure your **nginx** (or load balancer) forwards:

```nginx
proxy_set_header X-Forwarded-Proto $scheme;
```

without this, `SECURE_SSL_REDIRECT` will break.

### 2. Email Delivery

The OTP uses your existing Gmail SMTP config. If 2FA emails don't arrive:

- Check `.env`: `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` are correct
- Check Gmail's app-specific password (if 2FA is on your Gmail account)
- Check spam folder
- Logs will show delivery errors (run `python manage.py runserver` and watch console)

### 3. Admin URL Obfuscation

The path `/x7k9m2p4r1t8-secadmin/` is read from `ADMIN_URL_PREFIX` in your `.env`. Change it in production:

```env
ADMIN_URL_PREFIX=some-random-token-here
```

The old `/admin-panel/` will return 404 (blocked in [urls.py](hcllp/hcllp/urls.py)).

### 4. Session Security

Cookies are now:
- **HttpOnly** — JavaScript can't steal them
- **Secure** (in HTTPS mode) — sent only over HTTPS
- **SameSite=Lax** — CSRF-resistant

---

## Troubleshooting

**"Could not send the verification code" error?**

1. Check `.env` has valid `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`
2. Check the admin user has an email: `python manage.py shell -c "from django.contrib.auth import get_user_model; u = get_user_model().objects.get(username='abhishek.saini'); print(u.email)"`
3. Check Django logs for `send_mail` exceptions
4. If using Gmail, you may need an **app-specific password** instead of your actual password

**"Code expired" after entering it?**

The OTP is valid for **5 minutes** (set in `settings.py:ADMIN_OTP_TTL_SECONDS`). Re-request the code with the **Resend** button.

**Want to adjust OTP settings?**

Edit `settings.py`:

```python
ADMIN_OTP_TTL_SECONDS = 300        # 5 minutes
ADMIN_OTP_MAX_ATTEMPTS = 3         # wrong attempts
ADMIN_OTP_RESEND_COOLDOWN = 30     # seconds between resends
```

**Rate limiting is too aggressive?**

Edit `settings.py`:

```python
AXES_FAILURE_LIMIT = 5             # wrong passwords
AXES_COOLOFF_TIME = 1              # hours
```

---

## Files Modified

| File | Change |
|------|--------|
| `hcllp/requirements.txt` | Added `django-axes` |
| `hcllp/hcllp/settings.py` | Axes config, HTTPS, hardened cookies, password validators, ALLOWED_HOSTS |
| `hcllp/admin_ui/views.py` | 2FA flow: credentials → OTP email → verify → login |
| `hcllp/admin_ui/urls.py` | Added `/otp/` route |
| `hcllp/static/admin_panel/js/live-search.js` | Read search URL from `body[data-search-url]` |
| `hcllp/admin_ui/templates/admin_panel/base.html` | Inject search URL via data attribute |
| `hcllp/admin_panel/views.py` | Replace hardcoded `/admin-panel/` URLs with `reverse()` |
| **New:** `admin_ui/templates/admin_panel/auth/otp_verify.html` | OTP entry form |
| **New:** `admin_ui/templates/admin_panel/auth/locked_out.html` | Axes lockout page |
| **New:** `admin_ui/templates/admin_panel/emails/otp_code.{txt,html}` | OTP email body |

---

## Out of Scope (Future Work)

- Replace plaintext password in `core/middleware.py:10` (kept per your request)
- TOTP authenticator app support (email OTP only)
- "Remember this device" trust cookies
- Admin lockout alerts (Slack/email)
