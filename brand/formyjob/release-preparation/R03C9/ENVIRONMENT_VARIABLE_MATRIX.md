# Environment Variable Matrix

| Variable | Required | Purpose | Source |
|---|---|---|---|
| `DATABASE_URL` | Yes in staging | Supabase PostgreSQL session-pooler URL with verify-full TLS | Render secret |
| `JWT_SECRET_KEY` | Yes in staging | JWT signing secret, at least 32 characters | Owner secret |
| `OTP_VERIFIER_PEPPER` | Yes in staging | OTP verifier HMAC pepper, at least 32 characters | Owner secret |
| `RESEND_API_KEY` | Yes for Resend | HTTPS email delivery | Owner-provided Resend key |
| `EMAIL_FROM_ADDRESS` | Yes for Resend | Verified sender identity | Owner-provided verified domain |
| `CLIENT_IP_SOURCE` | Yes | Cloudflare client-IP resolution | Blueprint |
| `CLIENT_IP_HEADER` | Yes | Cloudflare client-IP header | Blueprint |
| `CLIENT_IP_REQUIRE_HEADER` | Yes | Fail closed when deployed header is absent | Blueprint |
| `FRONTEND_URL` | If a web origin is deployed | Allowed CORS origin(s), comma-separated | Owner-provided HTTPS origin |
| `PORT` | Platform | Dynamic Render listening port | Render |
| `APP_ENV` | Yes | Set to staging | Blueprint |
| `DATABASE_POOL_SIZE` | No | Small staged pool size | Blueprint default |
| `DATABASE_MAX_OVERFLOW` | No | Staged pool overflow | Blueprint default |
| `DATABASE_POOL_TIMEOUT` | No | Staged pool timeout | Blueprint default |

Existing compatibility variables such as `JWT_ISSUER=TUNTAS` and `JWT_AUDIENCE=tuntas-api` remain
unchanged. No secret value is recorded in this package or in `render.yaml`.
