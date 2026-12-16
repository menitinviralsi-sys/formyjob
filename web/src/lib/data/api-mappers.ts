import type {
  CurrentUserResponse,
  FollowUpResponse,
  FollowUpStatus,
  MatterPriority,
  MatterResponse,
  MatterStatus,
  MembershipResponse,
  TaskResponse,
  TaskStatus,
  WorkspaceDetail,
  WorkspaceSummary,
} from "../api/schemas";
import type {
  PreviewFollowUp,
  PreviewMatter,
  PreviewMember,
  PreviewProfile,
  PreviewStatus,
  PreviewTask,
  PreviewWorkspace,
} from "../preview/types";

const UNAVAILABLE = "TIDAK_TERSEDIA" as const;
const JAKARTA_OFFSET_MS = 7 * 60 * 60 * 1000;
const INDONESIAN_MONTHS = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "Mei",
  "Jun",
  "Jul",
  "Agu",
  "Sep",
  "Okt",
  "Nov",
  "Des",
] as const;

export class ApiMapperError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "ApiMapperError";
  }
}

interface JakartaDateParts {
  day: number;
  month: number;
  year: number;
  hour: number;
  minute: number;
}

function toJakartaParts(iso: string | null | undefined): JakartaDateParts | undefined {
  if (!iso) {
    return undefined;
  }
  const timestamp = Date.parse(iso);
  if (Number.isNaN(timestamp)) {
    return undefined;
  }
  const date = new Date(timestamp + JAKARTA_OFFSET_MS);
  return {
    day: date.getUTCDate(),
    month: date.getUTCMonth(),
    year: date.getUTCFullYear(),
    hour: date.getUTCHours(),
    minute: date.getUTCMinutes(),
  };
}

/** Formats an API timestamp as the short Indonesian date used by preview UI. */
export function formatPreviewDate(iso: string | null | undefined): string {
  const parts = toJakartaParts(iso);
  if (!parts) {
    return "";
  }
  return `${parts.day} ${INDONESIAN_MONTHS[parts.month]} ${parts.year}`;
}

/** Formats an API timestamp as an Asia/Jakarta date and 24-hour time. */
export function formatPreviewDateTime(iso: string | null | undefined): string {
  const parts = toJakartaParts(iso);
  if (!parts) {
    return "";
  }
  const hour = String(parts.hour).padStart(2, "0");
  const minute = String(parts.minute).padStart(2, "0");
  return `${parts.day} ${INDONESIAN_MONTHS[parts.month]} ${parts.year}, ${hour}:${minute}`;
}

export function mapWorkspaceRole(role: string | null): PreviewWorkspace["role"] {
  if (role === null) {
    return UNAVAILABLE;
  }
  if (role === "OWNER" || role === "ADMIN" || role === "MEMBER") {
    return role;
  }
  throw new ApiMapperError(`Unsupported workspace role: ${role}`);
}

function mapWorkspaceStatus(status: string): PreviewWorkspace["status"] {
  if (status === "ACTIVE") {
    return "AKTIF";
  }
  if (status === "CLOSED") {
    return "DITUTUP";
  }
  throw new ApiMapperError(`Unsupported workspace status: ${status}`);
}

export function mapWorkspaceSummaryToPreview(
  workspace: WorkspaceSummary,
): PreviewWorkspace {
  return {
    id: workspace.id,
    name: workspace.name,
    // The workspace API has no description field.
    description: "",
    status: mapWorkspaceStatus(workspace.status),
    role: mapWorkspaceRole(workspace.workspace_role),
    // Workspace summaries do not include updated_at; fetch detail for dates.
    updatedAt: "",
  };
}

export function mapWorkspaceDetailToPreview(
  workspace: WorkspaceDetail,
): PreviewWorkspace {
  return {
    id: workspace.id,
    name: workspace.name,
    description: "",
    status: mapWorkspaceStatus(workspace.status),
    role: mapWorkspaceRole(workspace.workspace_role),
    updatedAt: formatPreviewDate(workspace.updated_at),
  };
}

export function mapMatterStatus(status: MatterStatus): PreviewStatus {
  switch (status) {
    case "DRAFT":
      return "MENUNGGU";
    case "OPEN":
    case "REOPENED":
      return "AKTIF";
    case "IN_PROGRESS":
      return "DALAM_PROGRESS";
    case "COMPLETED":
      return "SELESAI";
    case "CANCELLED":
      return "DITUTUP";
  }
}

export function mapMatterPriority(
  priority: MatterPriority,
): PreviewMatter["priority"] {
  switch (priority) {
    case "LOW":
      return "RENDAH";
    case "MEDIUM":
      return "SEDANG";
    case "HIGH":
    case "CRITICAL":
      return "TINGGI";
  }
}

export function mapMatterToPreview(matter: MatterResponse): PreviewMatter {
  const workspaceId = matter.team_workspace_id ?? matter.personal_workspace_id;
  if (!workspaceId) {
    throw new ApiMapperError("Matter has no workspace identifier.");
  }
  return {
    id: matter.id,
    workspaceId,
    title: matter.title,
    // The matter API records category, not a client display name.
    client: "",
    status: mapMatterStatus(matter.status),
    priority: mapMatterPriority(matter.priority),
    dueDate: formatPreviewDate(matter.due_at),
    summary: matter.description ?? "",
  };
}

export function mapTaskStatus(status: TaskStatus): PreviewStatus {
  switch (status) {
    case "OPEN":
      return "AKTIF";
    case "IN_PROGRESS":
      return "DALAM_PROGRESS";
    case "COMPLETED":
      return "SELESAI";
    case "CANCELLED":
      return "DITUTUP";
  }
}

export function mapTaskToPreview(
  task: TaskResponse,
  workspaceId: string,
): PreviewTask {
  return {
    id: task.id,
    workspaceId,
    matterId: task.matter_id,
    title: task.title,
    status: mapTaskStatus(task.status),
    // Tasks do not have a priority field in the current backend contract.
    priority: UNAVAILABLE,
    dueDate: formatPreviewDate(task.due_at),
    // Only an assignee UUID is available; there is no user directory join yet.
    assignee: task.assignee_user_id ?? "",
    description: task.description ?? "",
  };
}

export function mapFollowUpStatus(
  status: FollowUpStatus,
): PreviewFollowUp["status"] {
  switch (status) {
    case "PENDING":
    case "POSTPONED":
      return "MENUNGGU";
    case "COMPLETED":
      return "SELESAI";
    case "CANCELLED":
      return "DIBATALKAN";
  }
}

export function mapFollowUpToPreview(
  followUp: FollowUpResponse,
  workspaceId: string,
): PreviewFollowUp {
  return {
    id: followUp.id,
    workspaceId,
    matterId: followUp.matter_id,
    // The follow-up API has no title field; note is the only text content.
    title: followUp.note ?? "",
    status: mapFollowUpStatus(followUp.status),
    // The follow-up API has no channel field.
    channel: UNAVAILABLE,
    dueAt: formatPreviewDateTime(followUp.due_at),
    notes: followUp.note ?? "",
  };
}

export function mapMembershipToPreview(
  membership: MembershipResponse,
): PreviewMember {
  const role = mapWorkspaceRole(membership.workspace_role);
  if (role === UNAVAILABLE) {
    throw new ApiMapperError("Membership has no workspace role.");
  }
  return {
    id: membership.user_id,
    workspaceId: membership.workspace_id,
    // Membership responses contain user_id only, without profile fields.
    name: "",
    email: "",
    role,
    status: membership.status === "ACTIVE" ? "AKTIF" : "DITUTUP",
    organizationPosition: membership.organization_position ?? "",
  };
}

export function mapCurrentUserToPreviewProfile(
  user: CurrentUserResponse,
): PreviewProfile {
  return {
    // /auth/me does not return a display name or timezone preference yet.
    displayName: "",
    email: user.email,
    role: user.global_role,
    timezone: "",
  };
}
