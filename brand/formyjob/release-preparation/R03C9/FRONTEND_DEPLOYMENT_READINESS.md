# Frontend Deployment Readiness

This repository has no static web application or Node SSR application. The Android application is
the only in-repository frontend.

The Android build uses `TUNTAS_API_BASE_URL` or `TUNTAS_PRODUCTION_API_BASE_URL` and rejects insecure
staging hosts. A real Render HTTPS hostname is required before an Android staging build. The existing
separate static landing page is GitHub Pages content and must not be configured as a Render Static
Site from this repository.
