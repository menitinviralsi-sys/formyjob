# FormyJob Resend OTP — Root Cause Investigation

**Investigation date:** 2026-12-14

**Repository revision examined:** `f5876f82c16e3681d1f00be485c97d68751e4f28`

**Scope:** Source, history, tests, and official Resend documentation review, followed by a minimal
diagnostic-only patch described below. No secret values were inspected or printed, no
email/Resend API request was sent, and no deployment or database was changed.

## Executive finding

There are two distinct findings:

1. **The reported HTTP 503 is the backend's deliberate mapping of an email-delivery failure.**
   The supplied log records an `HTTPError` with status 403 in the Resend sender path. The
   registration route converts `EmailDeliveryError` to HTTP 503. A successful health check does
   not exercise the Resend dependency and therefore does not establish that email delivery works.
2. **The exact reason for the outbound request's 403 is not recoverable from the supplied log.**
   The current diagnostic code reports `unavailable` whenever it cannot extract string-valued `name` and
   `message` fields from the response body. It does not record a sanitized response excerpt when
   JSON parsing fails or the body is empty. Therefore this log contains no distinguishable provider
   detail; it does not prove whether the provider rejected the API key, domain, account, recipient,
   or another condition. A response from an intermediary could also produce an HTTP 403.

The source's expected Resend request matches the current official Send Email API contract. No
source-level defect in the URL, method, headers, or payload has been found that by itself explains
the 403. The account-side cause and the exact code revision running on Render remain unverified.

## Findings and evidence

### Request construction

[`backend/app/services/email.py`](backend/app/services/email.py) constructs a request with:

- URL: `https://api.resend.com/emails`
- Method: `POST`
- `Authorization: Bearer <RESEND_API_KEY>`
- `Content-Type: application/json`
- JSON fields: `from` is the configured `EMAIL_FROM_ADDRESS`; `to` is a one-element address
  array; `subject` and plain-text `text` contain the existing FormyJob message.
- A 10-second urllib timeout; redirects are not followed.

The official [Resend Send Email reference](https://resend.com/docs/api-reference/emails/send-email)
documents the same endpoint, method, authentication, sender string (including `Name <email>`
format), recipient string or array, subject, and text body. A successful response contains an
email `id`, which the sender checks.

This comparison rules out a visible request-contract mismatch in the checked-in adapter. It does
not validate the effective environment values or the payload received by Resend in production.

### Provider selection and configuration

In [`backend/app/core/config.py`](backend/app/core/config.py), `email_provider` accepts `smtp`,
`resend`, or `cloudflare`, and currently defaults to `resend`. The Resend secret field is excluded
from the Settings representation. In staging/production, startup validation requires a non-empty
`RESEND_API_KEY` and `EMAIL_FROM_ADDRESS`; it cannot validate that the key is active, belongs to
the intended Resend team, has the correct permission/domain restriction, or that Resend currently
considers the domain verified.

`BaseSettings` reads the process environment and the file named `.env`; the checked-in
[`backend/.env.staging.example`](backend/.env.staging.example) is a placeholder template, not a
Render runtime configuration file. Render's actual environment can therefore differ from the
repository template. The `.env` file exists locally but was deliberately not opened.

The supplied log's `Resend email request failed` prefix and `HTTPError` indicate that the Resend
sender execution path made an HTTP request and received an HTTP error. With the current factory,
that path is selected when the effective `EMAIL_PROVIDER` is `resend`. It also means the effective
key and sender passed the sender's local presence checks. It does **not** prove that the key was
valid or accepted by Resend. The log alone cannot prove the Render deployment SHA or its effective
environment.

### HTTP error parsing at revision `f5876f8`

At the examined revision, the flow in [`email.py`](backend/app/services/email.py) was:

1. Catch `urllib.error.HTTPError`.
2. Read at most 65,536 bytes from the error response, then close it.
3. Parse JSON and accept a top-level `name`/`message`, or those values inside an `error` object
   (also accepting a string-valued `error` as the message).
4. Log sanitized values; missing or non-string fields become `unavailable`.

The sanitizer removes the configured key, recipient address, OTP/message body, bearer-like values,
email-shaped strings, and OTP-like digit sequences before writing parsed diagnostics. The public
exception remains `Email delivery is unavailable`; the API does not expose provider details.

The implementation at that revision had no response metadata or format indicator, and no fallback
for non-JSON, empty, non-object, differently shaped, unreadable, or truncated response bodies.
Those conditions all collapsed to
`provider_error_name=unavailable message=unavailable`. The shown log therefore establishes that
the parser yielded no usable fields, but does not identify which condition occurred. If the body
was a JSON object with string-valued root `name` and `message`, the current parser should extract
them; that possibility makes the Render revision and actual response body important evidence.

The tests at that revision mocked direct JSON error objects, malformed JSON, and an empty-details
JSON object. They did not capture the real production response envelope, response headers, or a
Render-to-Resend exchange. The follow-up tests described below still use mocks. See
[`backend/tests/unit/test_email.py`](backend/tests/unit/test_email.py).

### Registration behavior and 503

[`backend/app/api/account_registration.py`](backend/app/api/account_registration.py) obtains the
sender, calls the existing registration service, and maps `EmailDeliveryError` to HTTP 503. The
same route maps the resend cooldown separately to HTTP 429. This explains the reported API status
without indicating a health-check or database failure.

In [`backend/app/services/account_registration.py`](backend/app/services/account_registration.py),
the pending OTP challenge and its `last_sent_at` are committed before `send_otp` is called. A
provider failure can therefore leave a pending, undelivered challenge; another request during the
configured cooldown can receive 429. This is relevant to repeated user-visible failures, but it is
not the cause of the provider's 403 and is not changed by this investigation.

### Provider history

Local Git history confirms the implementation changed providers:

- `d89a8b3` and `d2aa78a` — Resend sender and sanitized error-detail parsing.
- `d511953` — replaced the Resend sender with Cloudflare and changed provider configuration.
- `f5876f8` — restored Resend as the default and reintroduced its REST sender and diagnostic
  parsing.

The checked-out `main` HEAD is the supplied `f5876f8...` revision. The working tree also contains
pre-existing unrelated local changes; they were not modified. Git state cannot establish which
revision Render actually deployed.

## Proven facts versus unproven causes

| Finding | Status | Evidence |
|---|---|---|
| An HTTP 403 occurred in the reported email-send path. | **Observed from supplied production log** | `HTTPError`, `http_status=403`, Resend failure logger prefix. |
| The registration route turns an email delivery failure into HTTP 503. | **Verified in source** | `EmailDeliveryError` handler in the registration route. |
| The production diagnostic contains no distinguishable provider details. | **Observed from supplied log** | Both fields are `unavailable`; the log does not reveal whether those are fallback values or literal response values. |
| The request shape in the checked-in Resend adapter matches the official send reference. | **Verified against current docs** | URL, POST, Bearer auth, JSON, `from`, `to`, `subject`, and `text`. |
| Render is using exactly commit `f5876f8`. | **Unverified** | No Render deployment access or deployment metadata was inspected. |
| The key is active, belongs to the intended team, and has Sending access with the correct domain restriction. | **Unverified** | These are dashboard/account properties, not checked by source validation. |
| `formyjob.my.id` is verified in the same Resend account as the key. | **Unverified here** | The owner previously reported verification; no Resend dashboard was accessed. |
| Resend blocked delivery because of a domain, key, account-policy, recipient, quota, or billing condition. | **Hypothesis; not established** | Several distinct 403 classes exist in Resend's error reference; the provider error name/message is missing. |

## Official Resend documentation comparison

The current [Errors reference](https://resend.com/docs/api-reference/errors) lists multiple 403
classes, including `invalid_permission`, an inactive `restricted_api_key`, a `suspended_api_key`,
the testing-domain recipient restriction, an unverified/mismatched domain, and account/plan
limitations. It also documents API-key-invalid cases with 401 responses. Consequently, a 403 alone
does not identify the rejected condition; “wrong API key” is not a sufficiently specific
diagnosis.

The [API key reference](https://resend.com/docs/api-reference/api-keys/create-api-key) says
`sending_access` keys may be restricted to a specific sending domain. The [verified domains
guide](https://resend.com/docs/dashboard/domains/introduction) requires a verified sending domain.
The [403 domain mismatch guide](https://resend.com/docs/knowledge-base/403-error-domain-mismatch)
requires the domain in `from` to match the verified domain. These settings must be confirmed in the
same Resend team/account as the deployed key.

## Evidence needed to identify the provider-side cause

No secret value or full recipient address is needed for these checks:

1. **Render deployment:** confirm the deployed commit SHA and deployment timestamp. In the service
   environment screen, verify only that `EMAIL_PROVIDER` is `resend`, `RESEND_API_KEY` is present,
   and `EMAIL_FROM_ADDRESS` is the intended sender. Do not copy, reveal, or screenshot the key.
2. **Resend API key page:** in the intended team, confirm the key is active (not deleted, inactive,
   or suspended), its permission is `Sending access`, and its optional domain restriction points
   to the exact verified sending domain. Do not reveal or regenerate the token for this check.
3. **Resend Domains page:** confirm the exact `formyjob.my.id` domain entry is fully verified in
   that same team/account and that the sender's domain matches it exactly.
4. **Account policy/usage:** check for account suspension, sending restrictions, billing/quota
   blocks, and any recipient/testing-mode restriction. Check whether the attempted recipient was
   eligible without disclosing their full address.
5. **Error evidence:** obtain the actual provider error `name` and `message` or response/request
   identifier from an authorized Resend/Render view, with API key, Authorization data, OTP, and
   complete email addresses removed. The supplied log does not contain this evidence.

## Recommended fix and implementation order

1. Verify the Render deployment SHA and the non-secret configuration checks above before changing
   credentials or code.
2. Use the Resend dashboard evidence to correct only the confirmed issue (for example, align the
   key's domain restriction, restore the intended key permission/status, verify the matching
   domain, or resolve an account restriction). Do not create a replacement key unless the
   dashboard confirms the existing one is unusable and the owner authorizes rotation.
3. The follow-up patch in the working tree adds allowlisted response metadata to the HTTP error log:
   server, content type, CF-Ray, Resend/request ID, and a JSON/HTML/other/empty/unreadable
   classification. Provider JSON `name`/`message` remain sanitized; response bodies and
   unapproved headers are not logged. The generic public 503 behavior is unchanged.
4. Mock tests cover a Resend-shaped JSON 403, a proxy-shaped HTML 403, an empty body, and
   sensitive values. They assert the body, Authorization data, API-key-like strings, OTP, and full
   email addresses do not appear in logs. Registration behavior is unchanged.
5. Before any deployment, verify the Render SHA/config and use a later owner-approved live test
   only if needed. Run the full backend suite, compile checks, and
   `git diff --check`. PostgreSQL tests require the isolated test database. Any live provider
   validation should be a separate, owner-approved test; none was sent during this investigation.

**Risk:** logging a response excerpt can leak data if it is treated as safe raw text. The excerpt
must be size-limited, have secrets and personal data redacted, and avoid headers. Correcting a
provider-side setting without first capturing its exact error class can mask the real account
condition or disrupt a valid key/domain setup.

## Initial investigation checks and limits

- Initial source/history review did not open `.env`; later test processes used the project Settings
  configuration as usual. No secret values were inspected or printed.
- `git diff --check`: **passed** (one Git LF/CRLF working-copy warning for an unrelated dirty
  documentation file; no whitespace error).
- At this initial stage, tests and compile checks were not rerun; earlier tests at revision
  `f5876f8` used mocks and did not verify live Resend behavior.

## Follow-up diagnostic patch and validation

The working tree now modifies [`backend/app/services/email.py`](backend/app/services/email.py) and
[`backend/tests/unit/test_email.py`](backend/tests/unit/test_email.py). On Resend `HTTPError`, logs
now include HTTP status, allowlisted `Server` and `Content-Type`, `CF-Ray`, `X-Resend-ID` or
request ID, and response format (`json`, `html`, `other`, `empty`, or `unreadable`). Parsed error
name/message remain sanitized. No body snippet or raw header set is logged. The existing sender
payload, endpoint, provider selection, OTP settings, and public 503 contract are unchanged.

The simulated proxy test proves the logger can distinguish an HTML response with `Server:
cloudflare`, a CF-Ray value, and a request ID while omitting its sensitive body. It is not evidence
that production returned those headers.

**Intermediary assessment: no strong production evidence yet.** The supplied 403 log has no response
headers or body format, so it cannot identify who generated the status. An empty Resend Dashboard
email log is compatible with a request rejected before an email record is created; it does not by
itself prove that the request failed before reaching Resend. If a future deployment logs an HTML
403, an intermediary-identifying `Server`/CF-Ray, and no Resend ID, that would be evidence leaning
toward an edge/intermediary response, but not conclusive by itself. A CF-Ray can identify Cloudflare
in the response path without proving which component generated the denial. A structured JSON
Resend error and Resend request ID would instead support a provider-generated response.

Validation after the patch:

- Email, email configuration, configuration, and registration endpoint tests: **61 passed**.
- `python -m compileall -q app tests`: **passed**.
- `git diff --check`: **passed**; Git emitted only the existing unrelated LF/CRLF warning.
- All provider tests use mocks. No email, Resend API request, deployment, database operation,
  commit, or push was performed.
