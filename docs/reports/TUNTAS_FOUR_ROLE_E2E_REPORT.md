# TUNTAS Four-Role E2E Report

**Date:** 2026-12-03  
**Status:** **BLOCKED — FREE-TIER STAGING FAILS SECURITY GATE; NO OTP DELIVERY**

## Role terminology

TUNTAS has separate authorization concepts. Global account roles are `SUPER_ADMIN`, `ADMIN`,
`MEMBER`, and `PERSONAL`. Team Workspace membership roles are `OWNER`, `ADMIN`, and `MEMBER`.
The requested `OWNER → MANAGER → SPV → STAFF` chain is the workspace-scoped
`organization_position` hierarchy; these four names must not be assigned as global roles.
Backend authorization remains authoritative.

## Environment and account provisioning

The owner selected Render Free + Neon Free at Rp0/month. Deployment stopped before provisioning:
Neon Free has no IP allow rules or private networking, so it cannot enforce backend-only database
access; Render Free also blocks SMTP ports used by the current OTP delivery path. No staging
environment, database, SMTP/OTP provider, or four test accounts exists. No account was created and
no password, token, or OTP was requested or recorded. The local PostgreSQL service was not used
for provisioning.

The approved path, once staging is authorized, is:

1. Register the OWNER account through the official registration OTP flow.
2. Create a Team Workspace as that authenticated account; the server assigns its workspace OWNER
   role and organization position without elevating its global role.
3. OWNER invites MANAGER, MANAGER invites SPV, then SPV invites STAFF, each through the official
   invitation-purpose OTP/grant and acceptance flow.
4. Verify account and membership isolation, UI availability, and direct FastAPI authorization
   independently for each account.

## Results

| Acceptance check | Result | Evidence |
|---|---|---|
| Four isolated test accounts provisioned | BLOCKED | No staging DB or authorized OTP service |
| Official registration/invitation flow | BLOCKED | No staging endpoint or mail delivery |
| OWNER authentication/session restoration | NOT TESTED | No test account |
| MANAGER authentication/session restoration | NOT TESTED | No test account |
| SPV authentication/session restoration | NOT TESTED | No test account |
| STAFF authentication/session restoration | NOT TESTED | No test account |
| Workspace and Personal Workspace isolation | NOT TESTED | No account/workspace data |
| UI role-based navigation for all four positions | NOT TESTED | Authenticated screens were not entered |
| Server-side allowed/denied operations by position | NOT TESTED | No authenticated API requests |
| Matter, Task, FollowUp, and personnel workflows | NOT TESTED | No staging data |
| Logout, reauthentication, and account switching | NOT TESTED | No authenticated session |

The backend unit suite passed **23/23** after the staging-config change. That does not constitute
four-account or PostgreSQL E2E evidence. The latest documented PostgreSQL integration suite from
the Phase 02D.5 report is historical and does not prove a remote role workflow.

## Next required action

Select a free PostgreSQL/OTP setup that satisfies backend-only database ingress and official OTP
delivery, or explicitly authorize a different security/cost approach. Do not provision Neon Free
under the current network-isolation requirement. Once a compliant staging environment exists,
provision accounts only through the official flows. Never share credentials or OTP values in
reports or chat.
