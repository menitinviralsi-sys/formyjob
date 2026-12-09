# Owner Action Register

| ID | Action | Status | Blocking effect |
|---|---|---|---|
| OA-R9-01 | Push/verify the repaired private Git tree | Required | Render and Android staging |
| OA-R9-02 | Provide owner-approved Supabase project and pooler values | Required | Backend startup |
| OA-R9-03 | Mount the real Supabase CA certificate in Render | Required | Backend startup |
| OA-R9-04 | Provide 32-character JWT secret and OTP pepper | Required | Staging startup |
| OA-R9-05 | Verify the Resend sender domain and create a sending-only key | Required | Email delivery |
| OA-R9-06 | Supply future web frontend HTTPS origin, if applicable | Optional | CORS |
| OA-R9-07 | Complete encrypted backup and isolated restore testing | Required | Remote migration |
| OA-R9-08 | Authorize creation of the Render Web Service | Required | External deployment |
| OA-R9-09 | Authorize remote migration only after backup and provider gates pass | Required | Database migration |
| OA-R9-10 | Record and approve the exact staging Render hostname | Required | Android staging build |

No external account, Render service, DNS record, Supabase setting, migration, email, deployment,
commit, or push was performed.
