# Render Architecture

The prepared architecture is one Render Web Service for the FastAPI backend. It uses the existing
Supabase PostgreSQL architecture and does not create a Render-managed database.

```text
Android / future approved web origin
  -> HTTPS
  -> Render FormyJob API Web Service
  -> Supabase PostgreSQL session pooler (TLS verify-full)
  -> Resend over HTTPS
```

No frontend Static Site is declared because no web application exists in this repository. The
separate landing page remains outside this repository and this Render Blueprint.
