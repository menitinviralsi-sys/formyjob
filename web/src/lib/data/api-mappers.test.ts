import { describe, expect, it } from "vitest";

import type {
  CurrentUserResponse,
  FollowUpResponse,
  MatterResponse,
  MembershipResponse,
  TaskResponse,
  WorkspaceDetail,
  WorkspaceSummary,
} from "../api/schemas";
import {
  ApiMapperError,
  formatPreviewDate,
  formatPreviewDateTime,
  mapCurrentUserToPreviewProfile,
  mapFollowUpStatus,
  mapFollowUpToPreview,
  mapMatterPriority,
  mapMatterStatus,
  mapMatterToPreview,
  mapMembershipToPreview,
  mapTaskToPreview,
  mapWorkspaceDetailToPreview,
  mapWorkspaceRole,
  mapWorkspaceSummaryToPreview,
} from "./api-mappers";

const USER_ID = "11111111-1111-4111-8111-111111111111";
const WORKSPACE_ID = "22222222-2222-4222-8222-222222222222";
const MATTER_ID = "33333333-3333-4333-8333-333333333333";
const TASK_ID = "44444444-4444-4444-8444-444444444444";
const FOLLOW_UP_ID = "55555555-5555-4555-8555-555555555555";
const MEMBERSHIP_ID = "66666666-6666-4666-8666-666666666666";
const TIMESTAMP = "2026-12-16T02:05:43Z";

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
  total_tasks: 2,
  completed_tasks: 1,
  pending_tasks: 1,
  calculated_progress_percentage: 50,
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
  due_at: "2026-12-16T18:30:00Z",
  previous_due_at: null,
  completed_at: null,
  revision: 1,
  created_at: TIMESTAMP,
  updated_at: TIMESTAMP,
  deleted_at: null,
  deleted_by: null,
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

const currentUser: CurrentUserResponse = {
  id: USER_ID,
  email: "user@example.test",
  global_role: "PERSONAL",
  account_status: "ACTIVE",
  last_login_at: null,
};

describe("API to preview mappers", () => {
  it("formats timestamps in Asia/Jakarta and handles empty values", () => {
    expect(formatPreviewDate(TIMESTAMP)).toBe("16 Des 2026");
    expect(formatPreviewDate("2026-12-16T18:30:00Z")).toBe("17 Des 2026");
    expect(formatPreviewDateTime("2026-12-16T18:30:00Z")).toBe(
      "17 Des 2026, 01:30",
    );
    expect(formatPreviewDate(null)).toBe("");
    expect(formatPreviewDate("not-a-date")).toBe("");
    expect(formatPreviewDateTime(undefined)).toBe("");
  });

  it("maps workspace summaries and details, marking missing fields explicitly", () => {
    expect(mapWorkspaceSummaryToPreview(workspaceSummary)).toEqual({
      id: WORKSPACE_ID,
      name: "Tim Operasi",
      description: "",
      status: "AKTIF",
      role: "ADMIN",
      updatedAt: "",
    });
    expect(mapWorkspaceDetailToPreview(workspaceDetail)).toEqual({
      id: WORKSPACE_ID,
      name: "Tim Operasi",
      description: "",
      status: "AKTIF",
      role: "ADMIN",
      updatedAt: "16 Des 2026",
    });
    expect(mapWorkspaceRole(null)).toBe("TIDAK_TERSEDIA");
    expect(() => mapWorkspaceRole("UNKNOWN")).toThrow(ApiMapperError);
  });

  it("maps matter statuses and priorities", () => {
    expect(
      ["DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "CANCELLED"].map(
        (status) => mapMatterStatus(status as Parameters<typeof mapMatterStatus>[0]),
      ),
    ).toEqual([
      "MENUNGGU",
      "AKTIF",
      "DALAM_PROGRESS",
      "SELESAI",
      "AKTIF",
      "DITUTUP",
    ]);
    expect(
      ["LOW", "MEDIUM", "HIGH", "CRITICAL"].map((priority) =>
        mapMatterPriority(priority as Parameters<typeof mapMatterPriority>[0]),
      ),
    ).toEqual(["RENDAH", "SEDANG", "TINGGI", "TINGGI"]);
  });

  it("maps matters, tasks, follow-ups, memberships, and profiles", () => {
    expect(mapMatterToPreview(matter)).toEqual({
      id: MATTER_ID,
      workspaceId: WORKSPACE_ID,
      title: "Judul pekerjaan",
      client: "",
      status: "DALAM_PROGRESS",
      priority: "TINGGI",
      dueDate: "16 Des 2026",
      summary: "Deskripsi pekerjaan",
    });

    expect(
      mapMatterToPreview({
        ...matter,
        team_workspace_id: null,
        personal_workspace_id: WORKSPACE_ID,
      }).workspaceId,
    ).toBe(WORKSPACE_ID);
    expect(() =>
      mapMatterToPreview({
        ...matter,
        team_workspace_id: null,
        personal_workspace_id: null,
      }),
    ).toThrow(ApiMapperError);

    expect(mapTaskToPreview(task, WORKSPACE_ID)).toEqual({
      id: TASK_ID,
      workspaceId: WORKSPACE_ID,
      matterId: MATTER_ID,
      title: "Tugas",
      status: "AKTIF",
      priority: "TIDAK_TERSEDIA",
      dueDate: "",
      assignee: USER_ID,
      description: "",
    });

    expect(
      ["PENDING", "COMPLETED", "POSTPONED", "CANCELLED"].map((status) =>
        mapFollowUpStatus(status as Parameters<typeof mapFollowUpStatus>[0]),
      ),
    ).toEqual(["MENUNGGU", "SELESAI", "MENUNGGU", "DIBATALKAN"]);

    expect(mapFollowUpToPreview(followUp, WORKSPACE_ID)).toEqual({
      id: FOLLOW_UP_ID,
      workspaceId: WORKSPACE_ID,
      matterId: MATTER_ID,
      title: "Catatan tindak lanjut",
      status: "MENUNGGU",
      channel: "TIDAK_TERSEDIA",
      dueAt: "17 Des 2026, 01:30",
      notes: "Catatan tindak lanjut",
    });

    expect(mapMembershipToPreview(membership)).toEqual({
      id: USER_ID,
      workspaceId: WORKSPACE_ID,
      name: "",
      email: "",
      role: "ADMIN",
      status: "AKTIF",
      organizationPosition: "MANAGER",
    });
    expect(
      mapMembershipToPreview({
        ...membership,
        status: "REVOKED",
        organization_position: null,
      }).status,
    ).toBe("DITUTUP");

    expect(mapCurrentUserToPreviewProfile(currentUser)).toEqual({
      displayName: "",
      email: "user@example.test",
      role: "PERSONAL",
      timezone: "",
    });
  });
});
