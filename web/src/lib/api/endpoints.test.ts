import { describe, expect, it } from "vitest";

import { createApiClient } from "./client";
import { createApiEndpoints } from "./endpoints";
import type { ApiLogger } from "./logging";
import { ApiError } from "./errors";
import type {
  FollowUpResponse,
  InvitationResponse,
  MatterResponse,
  MatterTimelineEntry,
  MembershipResponse,
  OrganizationPositionResponse,
  SyncMutationAcknowledgement,
  SyncRevisionConflict,
  TaskResponse,
  WorkspaceDetail,
  WorkspaceSummary,
} from "./schemas";

const BASE_URL = "https://formyjob-api-staging.onrender.com/api/v1";
const USER_ID = "11111111-1111-4111-8111-111111111111";
const OTHER_ID = "22222222-2222-4222-8222-222222222222";
const WORKSPACE_ID = "33333333-3333-4333-8333-333333333333";
const MATTER_ID = "44444444-4444-4444-8444-444444444444";
const TASK_ID = "55555555-5555-4555-8555-555555555555";
const FOLLOW_UP_ID = "66666666-6666-4666-8666-666666666666";
const MEMBERSHIP_ID = "77777777-7777-4777-8777-777777777777";
const INVITATION_ID = "88888888-8888-4888-9888-888888888888";
const OPERATION_ID = "99999999-9999-4999-8999-999999999999";
const GRANT_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa";
const CONFLICT_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb";
const TIMESTAMP = "2026-12-16T02:05:43Z";
const ACCESS_TOKEN = "access-token-value";

interface FetchCall {
  url: string;
  init: RequestInit;
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}

function noContent(): Response {
  return new Response(null, { status: 204 });
}

const silentLogger: ApiLogger = {
  warn() {},
  error() {},
};

function createHarness(responses: Response[]) {
  const calls: FetchCall[] = [];
  const fetchImpl = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const requestInit = init ?? {};
    calls.push({ url: String(input), init: requestInit });
    const response = responses.shift();
    if (!response) {
      throw new Error(
        `Unexpected request: ${requestInit.method ?? "GET"} ${String(input)}`,
      );
    }
    return response;
  }) as typeof fetch;
  const client = createApiClient({
    baseUrl: BASE_URL,
    timeoutMs: 5_000,
    fetchImpl,
    logger: silentLogger,
  });
  return { endpoints: createApiEndpoints(client), calls };
}

function headersOf(call: FetchCall): Record<string, string> {
  return (call.init.headers ?? {}) as Record<string, string>;
}

function bodyOf(call: FetchCall): unknown {
  return typeof call.init.body === "string"
    ? JSON.parse(call.init.body)
    : undefined;
}

const tokenResponse = {
  access_token: "access-token",
  refresh_token: "refresh-token",
  token_type: "bearer" as const,
  expires_in: 900,
};

const currentUser = {
  id: USER_ID,
  email: "user@example.test",
  global_role: "PERSONAL",
  account_status: "ACTIVE",
  last_login_at: null,
};

const workspaceSummary: WorkspaceSummary = {
  id: WORKSPACE_ID,
  workspace_type: "TEAM",
  name: "Tim Operasi",
  status: "ACTIVE",
  workspace_role: "ADMIN",
  revision: 3,
  mutations_allowed: true,
  organization_position: "MANAGER",
};

const workspaceDetail: WorkspaceDetail = {
  ...workspaceSummary,
  owner_user_id: USER_ID,
  updated_at: TIMESTAMP,
};

const workspaceCreateResponse = {
  id: WORKSPACE_ID,
  name: "Tim Baru",
  status: "ACTIVE",
  owner_user_id: USER_ID,
  revision: 1,
};

const organizationPosition: OrganizationPositionResponse = {
  workspace_id: WORKSPACE_ID,
  organization_position: "MANAGER",
  workspace_role: "ADMIN",
  can_invite_manager: true,
  can_invite_spv: true,
  can_invite_staff: true,
  can_manage_personnel: true,
};

const membership: MembershipResponse = {
  id: MEMBERSHIP_ID,
  workspace_id: WORKSPACE_ID,
  user_id: USER_ID,
  workspace_role: "ADMIN",
  status: "ACTIVE",
  revision: 1,
  status_changed_at: TIMESTAMP,
  revoked_at: null,
  organization_position: "MANAGER",
  reports_to_user_id: null,
};

const matter: MatterResponse = {
  id: MATTER_ID,
  owner_user_id: USER_ID,
  creator_user_id: USER_ID,
  personal_workspace_id: null,
  team_workspace_id: WORKSPACE_ID,
  category: "LEGAL",
  priority: "HIGH",
  status: "IN_PROGRESS",
  title: "Judul pekerjaan",
  description: "Deskripsi pekerjaan",
  due_at: TIMESTAMP,
  revision: 2,
  created_at: TIMESTAMP,
  updated_at: TIMESTAMP,
  deleted_at: null,
  deleted_by: null,
  total_tasks: 1,
  completed_tasks: 0,
  pending_tasks: 1,
  calculated_progress_percentage: 0,
};

const timelineEntry: MatterTimelineEntry = {
  id: OTHER_ID,
  action_type: "matter_created",
  actor_user_id: USER_ID,
  workspace_id: WORKSPACE_ID,
  previous_state: null,
  resulting_state: null,
  correlation_id: null,
  occurred_at: TIMESTAMP,
};

const task: TaskResponse = {
  id: TASK_ID,
  matter_id: MATTER_ID,
  assignee_user_id: USER_ID,
  title: "Tugas",
  description: null,
  status: "OPEN",
  sequence_number: 0,
  due_at: null,
  revision: 1,
  created_at: TIMESTAMP,
  updated_at: TIMESTAMP,
  deleted_at: null,
  deleted_by: null,
};

const followUp: FollowUpResponse = {
  id: FOLLOW_UP_ID,
  matter_id: MATTER_ID,
  task_id: null,
  owner_user_id: USER_ID,
  note: "Catatan tindak lanjut",
  status: "PENDING",
  due_at: TIMESTAMP,
  previous_due_at: null,
  completed_at: null,
  revision: 1,
  created_at: TIMESTAMP,
  updated_at: TIMESTAMP,
  deleted_at: null,
  deleted_by: null,
};

const acknowledgement: SyncMutationAcknowledgement = {
  operation_id: OPERATION_ID,
  entity_type: "matter",
  entity_id: MATTER_ID,
  status: "ACKNOWLEDGED",
  result_revision: 3,
  acknowledged_at: TIMESTAMP,
  deleted_at: TIMESTAMP,
  deleted_by: USER_ID,
};

const invitation: InvitationResponse = {
  id: INVITATION_ID,
  email_normalized: "staff@example.test",
  invitation_type: "STAFF",
  global_role: "PERSONNEL",
  workspace_role: "MEMBER",
  team_workspace_id: WORKSPACE_ID,
  status: "PENDING",
  expires_at: "2026-12-20T02:05:43Z",
  resend_count: 0,
  last_sent_at: TIMESTAMP,
  accepted_at: null,
  revoked_at: null,
  inviter_organization_position: "MANAGER",
  target_organization_position: "STAFF",
  supervisor_user_id: USER_ID,
};

describe("typed API endpoints", () => {
  it("wires health and authentication endpoints", async () => {
    const { endpoints, calls } = createHarness([
      json({ status: "alive" }),
      json({ status: "ready" }),
      json(tokenResponse),
      json(tokenResponse),
      noContent(),
      json(currentUser),
    ]);
    const auth = { accessToken: ACCESS_TOKEN };

    await expect(endpoints.health.live()).resolves.toEqual({ status: "alive" });
    await expect(endpoints.health.ready()).resolves.toEqual({
      status: "ready",
    });
    await expect(
      endpoints.auth.login({
        email: "user@example.test",
        password: "password-value",
      }),
    ).resolves.toEqual(tokenResponse);
    await expect(
      endpoints.auth.refresh({ refresh_token: "refresh-token" }),
    ).resolves.toEqual(tokenResponse);
    await expect(
      endpoints.auth.logout({ refresh_token: "refresh-token" }, auth),
    ).resolves.toBeUndefined();
    await expect(endpoints.auth.me(auth)).resolves.toEqual(currentUser);

    expect(calls.map((call) => call.url)).toEqual([
      `${BASE_URL}/health/live`,
      `${BASE_URL}/health/ready`,
      `${BASE_URL}/auth/login`,
      `${BASE_URL}/auth/refresh`,
      `${BASE_URL}/auth/logout`,
      `${BASE_URL}/auth/me`,
    ]);
    expect(calls.map((call) => call.init.method)).toEqual([
      "GET",
      "GET",
      "POST",
      "POST",
      "POST",
      "GET",
    ]);
    expect(headersOf(calls[0])).toEqual({ Accept: "application/json" });
    expect(headersOf(calls[2])).toEqual({
      Accept: "application/json",
      "Content-Type": "application/json",
    });
    expect(bodyOf(calls[2])).toEqual({
      email: "user@example.test",
      password: "password-value",
    });
    expect(bodyOf(calls[3])).toEqual({ refresh_token: "refresh-token" });
    expect(headersOf(calls[4])).toEqual({
      Accept: "application/json",
      "Content-Type": "application/json",
      Authorization: `Bearer ${ACCESS_TOKEN}`,
    });
    expect(bodyOf(calls[4])).toEqual({ refresh_token: "refresh-token" });
    expect(headersOf(calls[5])).toEqual({
      Accept: "application/json",
      Authorization: `Bearer ${ACCESS_TOKEN}`,
    });
  });

  it("wires registration, workspace, and member endpoints", async () => {
    const { endpoints, calls } = createHarness([
      json(
        { status: "If the email is eligible, a verification code has been sent" },
        202,
      ),
      json({ status: "VERIFIED" }),
      json({
        id: USER_ID,
        email: "new@example.test",
        global_role: "PERSONAL",
      }),
      json([workspaceSummary]),
      json(workspaceDetail),
      json(workspaceCreateResponse, 201),
      json(organizationPosition),
      json([membership]),
      json(membership, 201),
      json(membership),
      noContent(),
    ]);
    const auth = { accessToken: ACCESS_TOKEN };
    const ipContext = { clientIp: "203.0.113.10" };

    await expect(
      endpoints.registration.requestOtp(
        { email: "new@example.test" },
        ipContext,
      ),
    ).resolves.toMatchObject({ status: expect.stringContaining("verification") });
    await expect(
      endpoints.registration.verifyOtp(
        { email: "new@example.test", otp: "123456" },
        ipContext,
      ),
    ).resolves.toEqual({ status: "VERIFIED" });
    await expect(
      endpoints.registration.registerAccount({
        email: "new@example.test",
        otp: "123456",
        password: "password-value",
        confirm_password: "password-value",
      }),
    ).resolves.toEqual({
      id: USER_ID,
      email: "new@example.test",
      global_role: "PERSONAL",
    });
    await expect(endpoints.workspaces.list(auth)).resolves.toEqual([
      workspaceSummary,
    ]);
    await expect(
      endpoints.workspaces.get(WORKSPACE_ID, auth),
    ).resolves.toEqual(workspaceDetail);
    await expect(
      endpoints.workspaces.create(
        {
          name: "Tim Baru",
          owner_user_id: USER_ID,
          operation_id: OPERATION_ID,
        },
        auth,
      ),
    ).resolves.toEqual(workspaceCreateResponse);
    await expect(
      endpoints.workspaces.getOrganizationPosition(WORKSPACE_ID, auth),
    ).resolves.toEqual(organizationPosition);
    await expect(
      endpoints.workspaces.listMembers(
        WORKSPACE_ID,
        { limit: 50, offset: 0 },
        auth,
      ),
    ).resolves.toEqual([membership]);
    await expect(
      endpoints.workspaces.provisionMember(
        WORKSPACE_ID,
        {
          operation_id: OPERATION_ID,
          workspace_role: "MEMBER",
          email: "staff@example.test",
        },
        auth,
      ),
    ).resolves.toEqual(membership);
    await expect(
      endpoints.workspaces.updateMember(
        WORKSPACE_ID,
        USER_ID,
        { operation_id: OPERATION_ID, workspace_role: "ADMIN" },
        auth,
      ),
    ).resolves.toEqual(membership);
    await expect(
      endpoints.workspaces.revokeMember(
        WORKSPACE_ID,
        USER_ID,
        { operation_id: OPERATION_ID },
        auth,
      ),
    ).resolves.toBeUndefined();

    expect(calls.map((call) => call.url)).toEqual([
      `${BASE_URL}/registration/otp/request`,
      `${BASE_URL}/registration/otp/verify`,
      `${BASE_URL}/registration/account`,
      `${BASE_URL}/workspaces`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}`,
      `${BASE_URL}/workspaces`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/organization-position`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/members?limit=50&offset=0`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/members`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/members/${USER_ID}`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/members/${USER_ID}?operation_id=${OPERATION_ID}`,
    ]);
    expect(calls.map((call) => call.init.method)).toEqual([
      "POST",
      "POST",
      "POST",
      "GET",
      "GET",
      "POST",
      "GET",
      "GET",
      "POST",
      "PATCH",
      "DELETE",
    ]);

    expect(headersOf(calls[0])["CF-Connecting-IP"]).toBe("203.0.113.10");
    expect(headersOf(calls[0]).Authorization).toBeUndefined();
    expect(headersOf(calls[1])["CF-Connecting-IP"]).toBe("203.0.113.10");
    expect(headersOf(calls[1]).Authorization).toBeUndefined();
    expect(headersOf(calls[2])["CF-Connecting-IP"]).toBeUndefined();
    expect(headersOf(calls[2]).Authorization).toBeUndefined();
    expect(bodyOf(calls[0])).toEqual({ email: "new@example.test" });
    expect(bodyOf(calls[1])).toEqual({
      email: "new@example.test",
      otp: "123456",
    });
    expect(bodyOf(calls[2])).toEqual({
      email: "new@example.test",
      otp: "123456",
      password: "password-value",
      confirm_password: "password-value",
    });

    for (const index of [3, 4, 5, 6, 7, 8, 9, 10]) {
      expect(headersOf(calls[index]).Authorization).toBe(
        `Bearer ${ACCESS_TOKEN}`,
      );
    }
    expect(bodyOf(calls[5])).toEqual({
      name: "Tim Baru",
      owner_user_id: USER_ID,
      operation_id: OPERATION_ID,
    });
    expect(bodyOf(calls[8])).toEqual({
      operation_id: OPERATION_ID,
      workspace_role: "MEMBER",
      email: "staff@example.test",
    });
    expect(bodyOf(calls[9])).toEqual({
      operation_id: OPERATION_ID,
      workspace_role: "ADMIN",
    });
    expect(calls[10].init.body).toBeUndefined();
  });

  it("wires matter, task, and follow-up endpoints with revision parameters", async () => {
    const { endpoints, calls } = createHarness([
      json([matter]),
      json(matter),
      json(matter, 201),
      json(matter),
      json(acknowledgement),
      json(matter),
      json([timelineEntry]),
      json([task]),
      json(task),
      json(task, 201),
      json(task),
      json({ ...acknowledgement, entity_type: "task", entity_id: TASK_ID }),
      json(task),
      json([followUp]),
      json(followUp),
      json(followUp, 201),
      json(followUp),
      json({
        ...acknowledgement,
        entity_type: "follow_up",
        entity_id: FOLLOW_UP_ID,
      }),
      json(followUp),
    ]);
    const auth = { accessToken: ACCESS_TOKEN };

    await expect(
      endpoints.matters.list(
        WORKSPACE_ID,
        {
          limit: 25,
          offset: 0,
          status: "IN_PROGRESS",
          search: "kampanye",
        },
        auth,
      ),
    ).resolves.toEqual([matter]);
    await expect(endpoints.matters.get(MATTER_ID, auth)).resolves.toEqual(
      matter,
    );
    await expect(
      endpoints.matters.create(
        WORKSPACE_ID,
        {
          operation_id: OPERATION_ID,
          owner_user_id: USER_ID,
          category: "LEGAL",
          title: "Judul pekerjaan",
          description: "Deskripsi pekerjaan",
        },
        auth,
      ),
    ).resolves.toEqual(matter);
    await expect(
      endpoints.matters.update(
        MATTER_ID,
        {
          operation_id: OPERATION_ID,
          base_revision: 2,
          title: "Judul baru",
        },
        auth,
      ),
    ).resolves.toEqual(matter);
    await expect(
      endpoints.matters.delete(
        MATTER_ID,
        { operation_id: OPERATION_ID, base_revision: 2 },
        auth,
      ),
    ).resolves.toEqual(acknowledgement);
    await expect(
      endpoints.matters.restore(
        MATTER_ID,
        { operation_id: OPERATION_ID },
        auth,
      ),
    ).resolves.toEqual(matter);
    await expect(
      endpoints.matters.timeline(
        MATTER_ID,
        { limit: 100, offset: 0 },
        auth,
      ),
    ).resolves.toEqual([timelineEntry]);

    await expect(
      endpoints.tasks.list(
        MATTER_ID,
        { status: "OPEN", assignee_user_id: USER_ID },
        auth,
      ),
    ).resolves.toEqual([task]);
    await expect(endpoints.tasks.get(TASK_ID, auth)).resolves.toEqual(task);
    await expect(
      endpoints.tasks.create(
        MATTER_ID,
        {
          operation_id: OPERATION_ID,
          title: "Tugas",
          assignee_user_id: USER_ID,
        },
        auth,
      ),
    ).resolves.toEqual(task);
    await expect(
      endpoints.tasks.update(
        TASK_ID,
        { operation_id: OPERATION_ID, base_revision: 1, status: "COMPLETED" },
        auth,
      ),
    ).resolves.toEqual(task);
    await expect(
      endpoints.tasks.delete(
        TASK_ID,
        { operation_id: OPERATION_ID, base_revision: 1 },
        auth,
      ),
    ).resolves.toMatchObject({ entity_type: "task", entity_id: TASK_ID });
    await expect(
      endpoints.tasks.restore(TASK_ID, { operation_id: OPERATION_ID }, auth),
    ).resolves.toEqual(task);

    await expect(
      endpoints.followUps.list(
        MATTER_ID,
        { status: "PENDING", overdue: true },
        auth,
      ),
    ).resolves.toEqual([followUp]);
    await expect(endpoints.followUps.get(FOLLOW_UP_ID, auth)).resolves.toEqual(
      followUp,
    );
    await expect(
      endpoints.followUps.create(
        MATTER_ID,
        {
          operation_id: OPERATION_ID,
          note: "Catatan tindak lanjut",
          due_at: TIMESTAMP,
        },
        auth,
      ),
    ).resolves.toEqual(followUp);
    await expect(
      endpoints.followUps.update(
        FOLLOW_UP_ID,
        { operation_id: OPERATION_ID, base_revision: 1, status: "COMPLETED" },
        auth,
      ),
    ).resolves.toEqual(followUp);
    await expect(
      endpoints.followUps.delete(
        FOLLOW_UP_ID,
        { operation_id: OPERATION_ID, base_revision: 1 },
        auth,
      ),
    ).resolves.toMatchObject({
      entity_type: "follow_up",
      entity_id: FOLLOW_UP_ID,
    });
    await expect(
      endpoints.followUps.restore(
        FOLLOW_UP_ID,
        { operation_id: OPERATION_ID },
        auth,
      ),
    ).resolves.toEqual(followUp);

    expect(calls.map((call) => call.url)).toEqual([
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/matters?limit=25&offset=0&search=kampanye&status=IN_PROGRESS`,
      `${BASE_URL}/matters/${MATTER_ID}`,
      `${BASE_URL}/workspaces/${WORKSPACE_ID}/matters`,
      `${BASE_URL}/matters/${MATTER_ID}`,
      `${BASE_URL}/matters/${MATTER_ID}?base_revision=2&operation_id=${OPERATION_ID}`,
      `${BASE_URL}/matters/${MATTER_ID}/restore`,
      `${BASE_URL}/matters/${MATTER_ID}/timeline?limit=100&offset=0`,
      `${BASE_URL}/matters/${MATTER_ID}/tasks?assignee_user_id=${USER_ID}&status=OPEN`,
      `${BASE_URL}/tasks/${TASK_ID}`,
      `${BASE_URL}/matters/${MATTER_ID}/tasks`,
      `${BASE_URL}/tasks/${TASK_ID}`,
      `${BASE_URL}/tasks/${TASK_ID}?base_revision=1&operation_id=${OPERATION_ID}`,
      `${BASE_URL}/tasks/${TASK_ID}/restore?operation_id=${OPERATION_ID}`,
      `${BASE_URL}/matters/${MATTER_ID}/follow-ups?overdue=true&status=PENDING`,
      `${BASE_URL}/follow-ups/${FOLLOW_UP_ID}`,
      `${BASE_URL}/matters/${MATTER_ID}/follow-ups`,
      `${BASE_URL}/follow-ups/${FOLLOW_UP_ID}`,
      `${BASE_URL}/follow-ups/${FOLLOW_UP_ID}?base_revision=1&operation_id=${OPERATION_ID}`,
      `${BASE_URL}/follow-ups/${FOLLOW_UP_ID}/restore?operation_id=${OPERATION_ID}`,
    ]);
    expect(calls.map((call) => call.init.method)).toEqual([
      "GET",
      "GET",
      "POST",
      "PATCH",
      "DELETE",
      "POST",
      "GET",
      "GET",
      "GET",
      "POST",
      "PATCH",
      "DELETE",
      "POST",
      "GET",
      "GET",
      "POST",
      "PATCH",
      "DELETE",
      "POST",
    ]);

    for (const call of calls) {
      expect(headersOf(call).Authorization).toBe(`Bearer ${ACCESS_TOKEN}`);
    }

    expect(bodyOf(calls[2])).toEqual({
      operation_id: OPERATION_ID,
      owner_user_id: USER_ID,
      category: "LEGAL",
      title: "Judul pekerjaan",
      description: "Deskripsi pekerjaan",
    });
    expect(bodyOf(calls[3])).toEqual({
      operation_id: OPERATION_ID,
      base_revision: 2,
      title: "Judul baru",
    });
    expect(calls[4].init.body).toBeUndefined();
    expect(bodyOf(calls[5])).toEqual({ operation_id: OPERATION_ID });
    expect(bodyOf(calls[9])).toEqual({
      operation_id: OPERATION_ID,
      title: "Tugas",
      assignee_user_id: USER_ID,
    });
    expect(bodyOf(calls[10])).toEqual({
      operation_id: OPERATION_ID,
      base_revision: 1,
      status: "COMPLETED",
    });
    expect(calls[11].init.body).toBeUndefined();
    expect(calls[12].init.body).toBeUndefined();
    expect(bodyOf(calls[15])).toEqual({
      operation_id: OPERATION_ID,
      note: "Catatan tindak lanjut",
      due_at: TIMESTAMP,
    });
    expect(bodyOf(calls[16])).toEqual({
      operation_id: OPERATION_ID,
      base_revision: 1,
      status: "COMPLETED",
    });
    expect(calls[17].init.body).toBeUndefined();
    expect(calls[18].init.body).toBeUndefined();
  });

  it("wires invitation endpoints with type query and OTP client IP", async () => {
    const { endpoints, calls } = createHarness([
      json(
        { status: "Jika undangan tersedia, kode verifikasi telah dikirim" },
        202,
      ),
      json({ status: "VERIFIED", grant_id: GRANT_ID }),
      json(invitation),
      json([invitation]),
      json([invitation]),
      json([invitation]),
      json({ status: "PENDING" }),
      json({ status: "REVOKED" }),
      json({ status: "ACCEPTED", user_id: USER_ID }),
      json({ status: "ACCEPTED", user_id: USER_ID }),
    ]);
    const auth = { accessToken: ACCESS_TOKEN };

    await expect(
      endpoints.invitations.requestOtp(
        { email: "staff@example.test" },
        { clientIp: "203.0.113.10" },
      ),
    ).resolves.toMatchObject({ status: expect.stringContaining("undangan") });
    await expect(
      endpoints.invitations.verifyOtp(
        { email: "staff@example.test", otp: "123456" },
        { clientIp: "203.0.113.10" },
      ),
    ).resolves.toEqual({ status: "VERIFIED", grant_id: GRANT_ID });
    await expect(
      endpoints.invitations.create(
        {
          email: "staff@example.test",
          team_workspace_ids: [WORKSPACE_ID],
        },
        "STAFF",
        auth,
      ),
    ).resolves.toEqual(invitation);
    await expect(
      endpoints.invitations.listAvailable({
        email: "staff@example.test",
        grant_id: GRANT_ID,
      }),
    ).resolves.toEqual([invitation]);
    await expect(endpoints.invitations.listMine(auth)).resolves.toEqual([
      invitation,
    ]);
    await expect(
      endpoints.invitations.list({ invitation_type: "MANAGER" }, auth),
    ).resolves.toEqual([invitation]);
    await expect(
      endpoints.invitations.resend(INVITATION_ID, auth),
    ).resolves.toEqual({ status: "PENDING" });
    await expect(
      endpoints.invitations.revoke(INVITATION_ID, auth),
    ).resolves.toEqual({ status: "REVOKED" });
    await expect(
      endpoints.invitations.accept(
        INVITATION_ID,
        {
          email: "staff@example.test",
          password: "password-value",
          confirm_password: "password-value",
          grant_id: GRANT_ID,
        },
        auth,
      ),
    ).resolves.toEqual({ status: "ACCEPTED", user_id: USER_ID });
    await expect(
      endpoints.invitations.accept(INVITATION_ID, {
        email: "staff@example.test",
      }),
    ).resolves.toEqual({ status: "ACCEPTED", user_id: USER_ID });

    expect(calls.map((call) => call.url)).toEqual([
      `${BASE_URL}/invitations/otp/request`,
      `${BASE_URL}/invitations/otp/verify`,
      `${BASE_URL}/invitations?invitation_type=STAFF`,
      `${BASE_URL}/invitations/available?email=staff%40example.test&grant_id=${GRANT_ID}`,
      `${BASE_URL}/invitations/mine`,
      `${BASE_URL}/invitations?invitation_type=MANAGER`,
      `${BASE_URL}/invitations/${INVITATION_ID}/resend`,
      `${BASE_URL}/invitations/${INVITATION_ID}/revoke`,
      `${BASE_URL}/invitations/${INVITATION_ID}/accept`,
      `${BASE_URL}/invitations/${INVITATION_ID}/accept`,
    ]);
    expect(calls.map((call) => call.init.method)).toEqual([
      "POST",
      "POST",
      "POST",
      "GET",
      "GET",
      "GET",
      "POST",
      "POST",
      "POST",
      "POST",
    ]);

    expect(headersOf(calls[0])["CF-Connecting-IP"]).toBe("203.0.113.10");
    expect(headersOf(calls[0]).Authorization).toBeUndefined();
    expect(headersOf(calls[1])["CF-Connecting-IP"]).toBe("203.0.113.10");
    expect(bodyOf(calls[0])).toEqual({ email: "staff@example.test" });
    expect(bodyOf(calls[1])).toEqual({
      email: "staff@example.test",
      otp: "123456",
    });
    expect(headersOf(calls[2]).Authorization).toBe(
      `Bearer ${ACCESS_TOKEN}`,
    );
    expect(bodyOf(calls[2])).toEqual({
      email: "staff@example.test",
      team_workspace_ids: [WORKSPACE_ID],
    });
    expect(headersOf(calls[3]).Authorization).toBeUndefined();
    expect(calls[3].init.body).toBeUndefined();
    expect(headersOf(calls[4]).Authorization).toBe(
      `Bearer ${ACCESS_TOKEN}`,
    );
    expect(headersOf(calls[5]).Authorization).toBe(
      `Bearer ${ACCESS_TOKEN}`,
    );
    expect(calls[6].init.body).toBeUndefined();
    expect(headersOf(calls[6])["Content-Type"]).toBeUndefined();
    expect(headersOf(calls[6]).Authorization).toBe(
      `Bearer ${ACCESS_TOKEN}`,
    );
    expect(calls[7].init.body).toBeUndefined();
    expect(headersOf(calls[7]).Authorization).toBe(
      `Bearer ${ACCESS_TOKEN}`,
    );
    expect(headersOf(calls[8]).Authorization).toBe(
      `Bearer ${ACCESS_TOKEN}`,
    );
    expect(bodyOf(calls[8])).toEqual({
      email: "staff@example.test",
      password: "password-value",
      confirm_password: "password-value",
      grant_id: GRANT_ID,
    });
    expect(headersOf(calls[9]).Authorization).toBeUndefined();
    expect(bodyOf(calls[9])).toEqual({ email: "staff@example.test" });
  });

  it("surfaces revision conflicts from mutation endpoints as ApiError", async () => {
    const conflict: SyncRevisionConflict = {
      error_code: "REVISION_CONFLICT",
      conflict_id: CONFLICT_ID,
      operation_id: OPERATION_ID,
      entity_type: "matter",
      entity_id: MATTER_ID,
      base_revision: 1,
      server_revision: 2,
      conflict_type: "CONCURRENT_UPDATE",
      resolution_status: "PENDING",
      server_entity: { title: "Judul server" },
      local_payload: { title: "Judul lokal" },
      server_updated_at: TIMESTAMP,
    };
    const { endpoints } = createHarness([json(conflict, 409)]);

    try {
      await endpoints.matters.delete(
        MATTER_ID,
        { operation_id: OPERATION_ID, base_revision: 1 },
        { accessToken: ACCESS_TOKEN },
      );
      throw new Error("Expected revision conflict.");
    } catch (error) {
      expect(error).toBeInstanceOf(ApiError);
      const apiError = error as ApiError;
      expect(apiError.code).toBe("REVISION_CONFLICT");
      expect(apiError.isRevisionConflict).toBe(true);
      expect(apiError.status).toBe(409);
      expect(apiError.conflict).toEqual(conflict);
    }
  });
});
