# Render Deployment Configuration

The root [render.yaml](/C:/Project/FormyJob-Recovery/render.yaml) Blueprint declares:

| Setting | Value |
|---|---|
| Service type | Web Service |
| Name | `formyjob-api-staging` |
| Runtime | Python |
| Plan | Free |
| Region | Singapore |
| Root directory | `backend` |
| Build command | `pip install .` |
| Start command | `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers` |
| Health check | `/api/v1/health/ready` |

The Blueprint does not declare migrations in the build or startup path. It does not create a
Render PostgreSQL database. Secret values are marked `sync: false` and must be entered in Render.

The CA certificate is not embedded in `render.yaml`; it must be mounted as an owner-controlled
Render secret file at the exact `sslrootcert` path used by `DATABASE_URL`.
