import { z } from "zod";

export const uuidSchema = z.guid();
export const timestampSchema = z.iso.datetime({ offset: true });
export const nullableTimestampSchema = timestampSchema.nullable();

// Health

export const healthLiveResponseSchema = z.object({
  status: z.literal("alive"),
});
export type HealthLiveResponse = z.infer<typeof healthLiveResponseSchema>;

export const healthReadyResponseSchema = z.object({
  status: z.literal("ready"),
});
export type HealthReadyResponse = z.infer<typeof healthReadyResponseSchema>;

// Authentication

export const tokenResponseSchema = z.object({
  access_token: z.string().min(1),
  refresh_token: z.string().min(1),
  token_type: z.literal("bearer"),
  expires_in: z.number().int().nonnegative(),
});
export type TokenResponse = z.infer<typeof tokenResponseSchema>;

export const currentUserResponseSchema = z.object({
  id: uuidSchema,
  email: z.string(),
  global_role: z.string(),
  account_status: z.string(),
  last_login_at: nullableTimestampSchema,
});
export type CurrentUserResponse = z.infer<typeof currentUserResponseSchema>;

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RefreshRequest {
  refresh_token: string;
}

export interface LogoutRequest {
  refresh_token: string;
}

// Registration

export interface RegistrationOtpRequest {
  email: string;
}

export interface RegistrationOtpVerifyRequest {
  email: string;
  otp: string;
}

export interface RegistrationRequest {
  email: string;
  otp: string;
  password: string;
  confirm_password: string;
}

export const registrationOtpRequestResponseSchema = z.object({
  status: z.string().min(1),
});
export type RegistrationOtpRequestResponse = z.infer<
  typeof registrationOtpRequestResponseSchema
>;

export const registrationOtpVerifyResponseSchema = z.object({
  status: z.literal("VERIFIED"),
});
export type RegistrationOtpVerifyResponse = z.infer<
  typeof registrationOtpVerifyResponseSchema
>;

export const registrationResponseSchema = z.object({
  id: uuidSchema,
  email: z.string(),
  global_role: z.string(),
});
export type RegistrationResponse = z.infer<typeof registrationResponseSchema>;

// Workspaces and memberships

export const workspaceSummarySchema = z.object({
  id: uuidSchema,
  workspace_type: z.string(),
  name: z.string(),
  status: z.string(),
  workspace_role: z.string().nullable(),
  revision: z.number().int().nonnegative(),
  mutations_allowed: z.boolean(),
  organization_position: z.string().nullable(),
});
export type WorkspaceSummary = z.infer<typeof workspaceSummarySchema>;

export const workspaceDetailSchema = workspaceSummarySchema.extend({
  owner_user_id: uuidSchema,
  updated_at: timestampSchema,
});
export type WorkspaceDetail = z.infer<typeof workspaceDetailSchema>;

export const workspaceCreateResponseSchema = z.object({
  id: uuidSchema,
  name: z.string(),
  status: z.string(),
  owner_user_id: uuidSchema,
  revision: z.number().int().nonnegative(),
});
export type WorkspaceCreateResponse = z.infer<
  typeof workspaceCreateResponseSchema
>;

export const membershipResponseSchema = z.object({
  id: uuidSchema,
  workspace_id: uuidSchema,
  user_id: uuidSchema,
  workspace_role: z.string(),
  status: z.string(),
  revision: z.number().int().nonnegative(),
  status_changed_at: timestampSchema,
  revoked_at: nullableTimestampSchema,
  organization_position: z.string().nullable(),
  reports_to_user_id: uuidSchema.nullable(),
});
export type MembershipResponse = z.infer<typeof membershipResponseSchema>;

export const organizationPositionResponseSchema = z.object({
  workspace_id: uuidSchema,
  organization_position: z.string(),
  workspace_role: z.string(),
  can_invite_manager: z.boolean(),
  can_invite_spv: z.boolean(),
  can_invite_staff: z.boolean(),
  can_manage_personnel: z.boolean(),
});
export type OrganizationPositionResponse = z.infer<
  typeof organizationPositionResponseSchema
>;

export interface WorkspaceCreateRequest {
  name: string;
  owner_user_id?: string | null;
  operation_id: string;
}

export interface MembershipCreateRequest {
  operation_id: string;
  workspace_role?: "ADMIN" | "MEMBER";
  user_id?: string | null;
  email?: string | null;
}

export interface MembershipPatchRequest {
  operation_id: string;
  workspace_role?: "ADMIN" | "MEMBER" | "OWNER";
  status?: "ACTIVE" | "SUSPENDED" | "REVOKED";
}

// Matters

export const matterStatusSchema = z.enum([
  "DRAFT",
  "OPEN",
  "IN_PROGRESS",
  "COMPLETED",
  "REOPENED",
  "CANCELLED",
]);
export type MatterStatus = z.infer<typeof matterStatusSchema>;

export const matterPrioritySchema = z.enum([
  "LOW",
  "MEDIUM",
  "HIGH",
  "CRITICAL",
]);
export type MatterPriority = z.infer<typeof matterPrioritySchema>;

export const matterResponseSchema = z.object({
  id: uuidSchema,
  owner_user_id: uuidSchema,
  creator_user_id: uuidSchema,
  personal_workspace_id: uuidSchema.nullable(),
  team_workspace_id: uuidSchema.nullable(),
  category: z.string(),
  priority: matterPrioritySchema,
  status: matterStatusSchema,
  title: z.string(),
  description: z.string().nullable(),
  due_at: nullableTimestampSchema,
  revision: z.number().int().positive(),
  created_at: timestampSchema,
  updated_at: timestampSchema,
  deleted_at: nullableTimestampSchema,
  deleted_by: uuidSchema.nullable(),
  total_tasks: z.number().int().nonnegative(),
  completed_tasks: z.number().int().nonnegative(),
  pending_tasks: z.number().int().nonnegative(),
  calculated_progress_percentage: z.number().int().min(0).max(100),
});
export type MatterResponse = z.infer<typeof matterResponseSchema>;

export const matterTimelineEntrySchema = z.object({
  id: uuidSchema,
  action_type: z.string(),
  actor_user_id: uuidSchema,
  workspace_id: uuidSchema.nullable(),
  previous_state: z.record(z.string(), z.unknown()).nullable(),
  resulting_state: z.record(z.string(), z.unknown()).nullable(),
  correlation_id: uuidSchema.nullable(),
  occurred_at: timestampSchema,
});
export type MatterTimelineEntry = z.infer<typeof matterTimelineEntrySchema>;

export interface MatterCreateRequest {
  operation_id: string;
  owner_user_id: string;
  category: string;
  priority?: MatterPriority;
  status?: MatterStatus;
  title: string;
  description?: string | null;
  due_at?: string | null;
}

export interface MatterUpdateRequest {
  operation_id: string;
  base_revision: number;
  category?: string | null;
  priority?: MatterPriority | null;
  status?: MatterStatus | null;
  title?: string | null;
  description?: string | null;
  due_at?: string | null;
  owner_user_id?: string | null;
}

export interface MatterRestoreRequest {
  operation_id: string;
}

export type MatterTimelineQuery = {
  limit?: number;
  offset?: number;
};

export type MatterListQuery = {
  limit?: number;
  offset?: number;
  status?: MatterStatus;
  priority?: MatterPriority;
  category?: string;
  owner_user_id?: string;
  due_before?: string;
  due_after?: string;
  search?: string;
};

// Tasks

export const taskStatusSchema = z.enum([
  "OPEN",
  "IN_PROGRESS",
  "COMPLETED",
  "CANCELLED",
]);
export type TaskStatus = z.infer<typeof taskStatusSchema>;

export const taskResponseSchema = z.object({
  id: uuidSchema,
  matter_id: uuidSchema,
  assignee_user_id: uuidSchema.nullable(),
  title: z.string(),
  description: z.string().nullable(),
  status: taskStatusSchema,
  sequence_number: z.number().int().nonnegative().nullable(),
  due_at: nullableTimestampSchema,
  revision: z.number().int().positive(),
  created_at: timestampSchema,
  updated_at: timestampSchema,
  deleted_at: nullableTimestampSchema,
  deleted_by: uuidSchema.nullable(),
});
export type TaskResponse = z.infer<typeof taskResponseSchema>;

export interface TaskCreateRequest {
  operation_id: string;
  title: string;
  description?: string | null;
  assignee_user_id?: string | null;
  status?: TaskStatus;
  sequence_number?: number | null;
  due_at?: string | null;
}

export interface TaskUpdateRequest {
  operation_id: string;
  base_revision: number;
  title?: string | null;
  description?: string | null;
  assignee_user_id?: string | null;
  status?: TaskStatus | null;
  sequence_number?: number | null;
  due_at?: string | null;
}

export type TaskListQuery = {
  limit?: number;
  offset?: number;
  status?: TaskStatus;
  assignee_user_id?: string;
  due_before?: string;
  due_after?: string;
  search?: string;
};

// Follow-ups

export const followUpStatusSchema = z.enum([
  "PENDING",
  "COMPLETED",
  "POSTPONED",
  "CANCELLED",
]);
export type FollowUpStatus = z.infer<typeof followUpStatusSchema>;

export const followUpResponseSchema = z.object({
  id: uuidSchema,
  matter_id: uuidSchema,
  task_id: uuidSchema.nullable(),
  owner_user_id: uuidSchema,
  note: z.string().nullable(),
  status: followUpStatusSchema,
  due_at: timestampSchema,
  previous_due_at: nullableTimestampSchema,
  completed_at: nullableTimestampSchema,
  revision: z.number().int().positive(),
  created_at: timestampSchema,
  updated_at: timestampSchema,
  deleted_at: nullableTimestampSchema,
  deleted_by: uuidSchema.nullable(),
});
export type FollowUpResponse = z.infer<typeof followUpResponseSchema>;

export interface FollowUpCreateRequest {
  operation_id: string;
  task_id?: string | null;
  note?: string | null;
  status?: FollowUpStatus;
  due_at: string;
}

export interface FollowUpUpdateRequest {
  operation_id: string;
  base_revision: number;
  task_id?: string | null;
  owner_user_id?: string | null;
  note?: string | null;
  status?: FollowUpStatus | null;
  due_at?: string | null;
}

export type FollowUpListQuery = {
  limit?: number;
  offset?: number;
  status?: FollowUpStatus;
  owner_user_id?: string;
  task_id?: string;
  due_before?: string;
  due_after?: string;
  overdue?: boolean;
  upcoming?: boolean;
  search?: string;
};

// Sync acknowledgements and conflicts

export const syncEntityTypeSchema = z.enum(["matter", "task", "follow_up"]);
export type SyncEntityType = z.infer<typeof syncEntityTypeSchema>;

export const syncMutationAcknowledgementSchema = z.object({
  operation_id: uuidSchema,
  entity_type: syncEntityTypeSchema,
  entity_id: uuidSchema,
  status: z.literal("ACKNOWLEDGED"),
  result_revision: z.number().int().positive(),
  acknowledged_at: timestampSchema,
  deleted_at: timestampSchema,
  deleted_by: uuidSchema,
});
export type SyncMutationAcknowledgement = z.infer<
  typeof syncMutationAcknowledgementSchema
>;

export const syncRevisionConflictSchema = z.object({
  error_code: z.literal("REVISION_CONFLICT"),
  conflict_id: uuidSchema,
  operation_id: uuidSchema,
  entity_type: syncEntityTypeSchema,
  entity_id: uuidSchema,
  base_revision: z.number().int().positive(),
  server_revision: z.number().int().positive(),
  conflict_type: z.enum([
    "CONCURRENT_UPDATE",
    "DELETE_VS_UPDATE",
    "UPDATE_VS_DELETE",
  ]),
  resolution_status: z.enum(["PENDING", "PROCESSING", "RESOLVED", "REJECTED"]),
  server_entity: z.record(z.string(), z.unknown()),
  local_payload: z.record(z.string(), z.unknown()),
  server_updated_at: timestampSchema,
});
export type SyncRevisionConflict = z.infer<typeof syncRevisionConflictSchema>;

// Invitations

export type InvitationType = "MANAGER" | "SPV" | "STAFF";

export interface InvitationCreateRequest {
  email: string;
  team_workspace_ids: string[];
}

export interface InvitationAcceptRequest {
  email: string;
  password?: string | null;
  confirm_password?: string | null;
  grant_id?: string | null;
}

export interface InvitationListQuery {
  invitation_type?: string;
}

export interface InvitationAvailableQuery {
  email: string;
  grant_id: string;
}

export const invitationOtpRequestResponseSchema = z.object({
  status: z.string().min(1),
});
export type InvitationOtpRequestResponse = z.infer<
  typeof invitationOtpRequestResponseSchema
>;

export const invitationOtpVerifyResponseSchema = z.object({
  status: z.literal("VERIFIED"),
  grant_id: uuidSchema,
});
export type InvitationOtpVerifyResponse = z.infer<
  typeof invitationOtpVerifyResponseSchema
>;

export const invitationResponseSchema = z.object({
  id: uuidSchema,
  email_normalized: z.string(),
  invitation_type: z.string(),
  global_role: z.string(),
  workspace_role: z.string(),
  team_workspace_id: uuidSchema,
  status: z.string(),
  expires_at: timestampSchema,
  resend_count: z.number().int().nonnegative(),
  last_sent_at: timestampSchema,
  accepted_at: nullableTimestampSchema,
  revoked_at: nullableTimestampSchema,
  inviter_organization_position: z.string().nullable(),
  target_organization_position: z.string().nullable(),
  supervisor_user_id: uuidSchema.nullable(),
});
export type InvitationResponse = z.infer<typeof invitationResponseSchema>;

export const invitationResendResponseSchema = z.object({
  status: z.literal("PENDING"),
});
export type InvitationResendResponse = z.infer<
  typeof invitationResendResponseSchema
>;

export const invitationRevokeResponseSchema = z.object({
  status: z.literal("REVOKED"),
});
export type InvitationRevokeResponse = z.infer<
  typeof invitationRevokeResponseSchema
>;

export const invitationAcceptResponseSchema = z.object({
  status: z.literal("ACCEPTED"),
  user_id: uuidSchema,
});
export type InvitationAcceptResponse = z.infer<
  typeof invitationAcceptResponseSchema
>;
