import { getApiClient, type ApiClient } from "./client";
import {
  currentUserResponseSchema,
  followUpResponseSchema,
  healthLiveResponseSchema,
  healthReadyResponseSchema,
  invitationAcceptResponseSchema,
  invitationOtpRequestResponseSchema,
  invitationOtpVerifyResponseSchema,
  invitationResendResponseSchema,
  invitationResponseSchema,
  invitationRevokeResponseSchema,
  matterResponseSchema,
  matterTimelineEntrySchema,
  membershipResponseSchema,
  organizationPositionResponseSchema,
  registrationOtpRequestResponseSchema,
  registrationOtpVerifyResponseSchema,
  registrationResponseSchema,
  syncMutationAcknowledgementSchema,
  taskResponseSchema,
  tokenResponseSchema,
  workspaceCreateResponseSchema,
  workspaceDetailSchema,
  workspaceSummarySchema,
  type FollowUpCreateRequest,
  type FollowUpListQuery,
  type FollowUpResponse,
  type FollowUpUpdateRequest,
  type InvitationAcceptRequest,
  type InvitationAcceptResponse,
  type InvitationAvailableQuery,
  type InvitationCreateRequest,
  type InvitationListQuery,
  type InvitationOtpRequestResponse,
  type InvitationOtpVerifyResponse,
  type InvitationResendResponse,
  type InvitationResponse,
  type InvitationRevokeResponse,
  type InvitationType,
  type LoginRequest,
  type LogoutRequest,
  type MatterCreateRequest,
  type MatterListQuery,
  type MatterResponse,
  type MatterRestoreRequest,
  type MatterTimelineEntry,
  type MatterTimelineQuery,
  type MatterUpdateRequest,
  type MembershipCreateRequest,
  type MembershipPatchRequest,
  type MembershipResponse,
  type OrganizationPositionResponse,
  type RefreshRequest,
  type RegistrationOtpRequest,
  type RegistrationOtpRequestResponse,
  type RegistrationOtpVerifyRequest,
  type RegistrationOtpVerifyResponse,
  type RegistrationRequest,
  type RegistrationResponse,
  type SyncMutationAcknowledgement,
  type TaskCreateRequest,
  type TaskListQuery,
  type TaskResponse,
  type TaskUpdateRequest,
  type TokenResponse,
  type WorkspaceCreateRequest,
  type WorkspaceCreateResponse,
} from "./schemas";
import { encodePathSegment } from "./url";

export interface AuthenticatedContext {
  readonly accessToken: string;
}

export interface OptionalAuthenticatedContext {
  readonly accessToken?: string;
}

export interface ClientIpContext {
  readonly clientIp?: string;
}

export type PaginationQuery = {
  limit?: number;
  offset?: number;
};

export interface OperationIdParams {
  operation_id: string;
}

export interface MutationDeleteParams extends OperationIdParams {
  base_revision: number;
}

export type InvitationOtpRequest = RegistrationOtpRequest;
export type InvitationOtpVerifyRequest = RegistrationOtpVerifyRequest;

export function createApiEndpoints(client: ApiClient) {
  return {
    health: {
      live: () =>
        client.request({
          method: "GET",
          path: "/health/live",
          schema: healthLiveResponseSchema,
        }),
      ready: () =>
        client.request({
          method: "GET",
          path: "/health/ready",
          schema: healthReadyResponseSchema,
        }),
    },

    auth: {
      login: (input: LoginRequest): Promise<TokenResponse> =>
        client.request({
          method: "POST",
          path: "/auth/login",
          body: input,
          schema: tokenResponseSchema,
        }),
      refresh: (input: RefreshRequest): Promise<TokenResponse> =>
        client.request({
          method: "POST",
          path: "/auth/refresh",
          body: input,
          schema: tokenResponseSchema,
        }),
      logout: (
        input: LogoutRequest,
        context: AuthenticatedContext,
      ): Promise<void> =>
        client.requestVoid({
          method: "POST",
          path: "/auth/logout",
          body: input,
          accessToken: context.accessToken,
          expectNoContent: true,
        }),
      me: (context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: "/auth/me",
          accessToken: context.accessToken,
          schema: currentUserResponseSchema,
        }),
    },

    registration: {
      requestOtp: (
        input: RegistrationOtpRequest,
        context: ClientIpContext = {},
      ): Promise<RegistrationOtpRequestResponse> =>
        client.request({
          method: "POST",
          path: "/registration/otp/request",
          body: input,
          clientIp: context.clientIp,
          schema: registrationOtpRequestResponseSchema,
        }),
      verifyOtp: (
        input: RegistrationOtpVerifyRequest,
        context: ClientIpContext = {},
      ): Promise<RegistrationOtpVerifyResponse> =>
        client.request({
          method: "POST",
          path: "/registration/otp/verify",
          body: input,
          clientIp: context.clientIp,
          schema: registrationOtpVerifyResponseSchema,
        }),
      registerAccount: (
        input: RegistrationRequest,
      ): Promise<RegistrationResponse> =>
        client.request({
          method: "POST",
          path: "/registration/account",
          body: input,
          schema: registrationResponseSchema,
        }),
    },

    workspaces: {
      list: (context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: "/workspaces",
          accessToken: context.accessToken,
          schema: workspaceSummarySchema.array(),
        }),
      get: (workspaceId: string, context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: `/workspaces/${encodePathSegment(workspaceId)}`,
          accessToken: context.accessToken,
          schema: workspaceDetailSchema,
        }),
      create: (
        input: WorkspaceCreateRequest,
        context: AuthenticatedContext,
      ): Promise<WorkspaceCreateResponse> =>
        client.request({
          method: "POST",
          path: "/workspaces",
          body: input,
          accessToken: context.accessToken,
          schema: workspaceCreateResponseSchema,
        }),
      getOrganizationPosition: (
        workspaceId: string,
        context: AuthenticatedContext,
      ): Promise<OrganizationPositionResponse> =>
        client.request({
          method: "GET",
          path: `/workspaces/${encodePathSegment(workspaceId)}/organization-position`,
          accessToken: context.accessToken,
          schema: organizationPositionResponseSchema,
        }),
      listMembers: (
        workspaceId: string,
        query: PaginationQuery,
        context: AuthenticatedContext,
      ): Promise<MembershipResponse[]> =>
        client.request({
          method: "GET",
          path: `/workspaces/${encodePathSegment(workspaceId)}/members`,
          query,
          accessToken: context.accessToken,
          schema: membershipResponseSchema.array(),
        }),
      provisionMember: (
        workspaceId: string,
        input: MembershipCreateRequest,
        context: AuthenticatedContext,
      ): Promise<MembershipResponse> =>
        client.request({
          method: "POST",
          path: `/workspaces/${encodePathSegment(workspaceId)}/members`,
          body: input,
          accessToken: context.accessToken,
          schema: membershipResponseSchema,
        }),
      updateMember: (
        workspaceId: string,
        userId: string,
        input: MembershipPatchRequest,
        context: AuthenticatedContext,
      ): Promise<MembershipResponse> =>
        client.request({
          method: "PATCH",
          path: `/workspaces/${encodePathSegment(workspaceId)}/members/${encodePathSegment(userId)}`,
          body: input,
          accessToken: context.accessToken,
          schema: membershipResponseSchema,
        }),
      revokeMember: (
        workspaceId: string,
        userId: string,
        params: OperationIdParams,
        context: AuthenticatedContext,
      ): Promise<void> =>
        client.requestVoid({
          method: "DELETE",
          path: `/workspaces/${encodePathSegment(workspaceId)}/members/${encodePathSegment(userId)}`,
          query: { operation_id: params.operation_id },
          accessToken: context.accessToken,
          expectNoContent: true,
        }),
    },

    matters: {
      list: (
        workspaceId: string,
        query: MatterListQuery,
        context: AuthenticatedContext,
      ): Promise<MatterResponse[]> =>
        client.request({
          method: "GET",
          path: `/workspaces/${encodePathSegment(workspaceId)}/matters`,
          query,
          accessToken: context.accessToken,
          schema: matterResponseSchema.array(),
        }),
      get: (matterId: string, context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: `/matters/${encodePathSegment(matterId)}`,
          accessToken: context.accessToken,
          schema: matterResponseSchema,
        }),
      create: (
        workspaceId: string,
        input: MatterCreateRequest,
        context: AuthenticatedContext,
      ): Promise<MatterResponse> =>
        client.request({
          method: "POST",
          path: `/workspaces/${encodePathSegment(workspaceId)}/matters`,
          body: input,
          accessToken: context.accessToken,
          schema: matterResponseSchema,
        }),
      update: (
        matterId: string,
        input: MatterUpdateRequest,
        context: AuthenticatedContext,
      ): Promise<MatterResponse> =>
        client.request({
          method: "PATCH",
          path: `/matters/${encodePathSegment(matterId)}`,
          body: input,
          accessToken: context.accessToken,
          schema: matterResponseSchema,
        }),
      delete: (
        matterId: string,
        params: MutationDeleteParams,
        context: AuthenticatedContext,
      ): Promise<SyncMutationAcknowledgement> =>
        client.request({
          method: "DELETE",
          path: `/matters/${encodePathSegment(matterId)}`,
          query: {
            operation_id: params.operation_id,
            base_revision: params.base_revision,
          },
          accessToken: context.accessToken,
          schema: syncMutationAcknowledgementSchema,
        }),
      restore: (
        matterId: string,
        input: MatterRestoreRequest,
        context: AuthenticatedContext,
      ): Promise<MatterResponse> =>
        client.request({
          method: "POST",
          path: `/matters/${encodePathSegment(matterId)}/restore`,
          body: input,
          accessToken: context.accessToken,
          schema: matterResponseSchema,
        }),
      timeline: (
        matterId: string,
        query: MatterTimelineQuery,
        context: AuthenticatedContext,
      ): Promise<MatterTimelineEntry[]> =>
        client.request({
          method: "GET",
          path: `/matters/${encodePathSegment(matterId)}/timeline`,
          query,
          accessToken: context.accessToken,
          schema: matterTimelineEntrySchema.array(),
        }),
    },

    tasks: {
      list: (
        matterId: string,
        query: TaskListQuery,
        context: AuthenticatedContext,
      ): Promise<TaskResponse[]> =>
        client.request({
          method: "GET",
          path: `/matters/${encodePathSegment(matterId)}/tasks`,
          query,
          accessToken: context.accessToken,
          schema: taskResponseSchema.array(),
        }),
      get: (taskId: string, context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: `/tasks/${encodePathSegment(taskId)}`,
          accessToken: context.accessToken,
          schema: taskResponseSchema,
        }),
      create: (
        matterId: string,
        input: TaskCreateRequest,
        context: AuthenticatedContext,
      ): Promise<TaskResponse> =>
        client.request({
          method: "POST",
          path: `/matters/${encodePathSegment(matterId)}/tasks`,
          body: input,
          accessToken: context.accessToken,
          schema: taskResponseSchema,
        }),
      update: (
        taskId: string,
        input: TaskUpdateRequest,
        context: AuthenticatedContext,
      ): Promise<TaskResponse> =>
        client.request({
          method: "PATCH",
          path: `/tasks/${encodePathSegment(taskId)}`,
          body: input,
          accessToken: context.accessToken,
          schema: taskResponseSchema,
        }),
      delete: (
        taskId: string,
        params: MutationDeleteParams,
        context: AuthenticatedContext,
      ): Promise<SyncMutationAcknowledgement> =>
        client.request({
          method: "DELETE",
          path: `/tasks/${encodePathSegment(taskId)}`,
          query: {
            operation_id: params.operation_id,
            base_revision: params.base_revision,
          },
          accessToken: context.accessToken,
          schema: syncMutationAcknowledgementSchema,
        }),
      restore: (
        taskId: string,
        params: OperationIdParams,
        context: AuthenticatedContext,
      ): Promise<TaskResponse> =>
        client.request({
          method: "POST",
          path: `/tasks/${encodePathSegment(taskId)}/restore`,
          query: { operation_id: params.operation_id },
          accessToken: context.accessToken,
          schema: taskResponseSchema,
        }),
    },

    followUps: {
      list: (
        matterId: string,
        query: FollowUpListQuery,
        context: AuthenticatedContext,
      ): Promise<FollowUpResponse[]> =>
        client.request({
          method: "GET",
          path: `/matters/${encodePathSegment(matterId)}/follow-ups`,
          query,
          accessToken: context.accessToken,
          schema: followUpResponseSchema.array(),
        }),
      get: (followUpId: string, context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: `/follow-ups/${encodePathSegment(followUpId)}`,
          accessToken: context.accessToken,
          schema: followUpResponseSchema,
        }),
      create: (
        matterId: string,
        input: FollowUpCreateRequest,
        context: AuthenticatedContext,
      ): Promise<FollowUpResponse> =>
        client.request({
          method: "POST",
          path: `/matters/${encodePathSegment(matterId)}/follow-ups`,
          body: input,
          accessToken: context.accessToken,
          schema: followUpResponseSchema,
        }),
      update: (
        followUpId: string,
        input: FollowUpUpdateRequest,
        context: AuthenticatedContext,
      ): Promise<FollowUpResponse> =>
        client.request({
          method: "PATCH",
          path: `/follow-ups/${encodePathSegment(followUpId)}`,
          body: input,
          accessToken: context.accessToken,
          schema: followUpResponseSchema,
        }),
      delete: (
        followUpId: string,
        params: MutationDeleteParams,
        context: AuthenticatedContext,
      ): Promise<SyncMutationAcknowledgement> =>
        client.request({
          method: "DELETE",
          path: `/follow-ups/${encodePathSegment(followUpId)}`,
          query: {
            operation_id: params.operation_id,
            base_revision: params.base_revision,
          },
          accessToken: context.accessToken,
          schema: syncMutationAcknowledgementSchema,
        }),
      restore: (
        followUpId: string,
        params: OperationIdParams,
        context: AuthenticatedContext,
      ): Promise<FollowUpResponse> =>
        client.request({
          method: "POST",
          path: `/follow-ups/${encodePathSegment(followUpId)}/restore`,
          query: { operation_id: params.operation_id },
          accessToken: context.accessToken,
          schema: followUpResponseSchema,
        }),
    },

    invitations: {
      requestOtp: (
        input: InvitationOtpRequest,
        context: ClientIpContext = {},
      ): Promise<InvitationOtpRequestResponse> =>
        client.request({
          method: "POST",
          path: "/invitations/otp/request",
          body: input,
          clientIp: context.clientIp,
          schema: invitationOtpRequestResponseSchema,
        }),
      verifyOtp: (
        input: InvitationOtpVerifyRequest,
        context: ClientIpContext = {},
      ): Promise<InvitationOtpVerifyResponse> =>
        client.request({
          method: "POST",
          path: "/invitations/otp/verify",
          body: input,
          clientIp: context.clientIp,
          schema: invitationOtpVerifyResponseSchema,
        }),
      create: (
        input: InvitationCreateRequest,
        invitationType: InvitationType,
        context: AuthenticatedContext,
      ): Promise<InvitationResponse> =>
        client.request({
          method: "POST",
          path: "/invitations",
          query: { invitation_type: invitationType },
          body: input,
          accessToken: context.accessToken,
          schema: invitationResponseSchema,
        }),
      listAvailable: (query: InvitationAvailableQuery) =>
        client.request({
          method: "GET",
          path: "/invitations/available",
          query: { email: query.email, grant_id: query.grant_id },
          schema: invitationResponseSchema.array(),
        }),
      listMine: (context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: "/invitations/mine",
          accessToken: context.accessToken,
          schema: invitationResponseSchema.array(),
        }),
      list: (query: InvitationListQuery, context: AuthenticatedContext) =>
        client.request({
          method: "GET",
          path: "/invitations",
          query: { invitation_type: query.invitation_type },
          accessToken: context.accessToken,
          schema: invitationResponseSchema.array(),
        }),
      resend: (
        invitationId: string,
        context: AuthenticatedContext,
      ): Promise<InvitationResendResponse> =>
        client.request({
          method: "POST",
          path: `/invitations/${encodePathSegment(invitationId)}/resend`,
          accessToken: context.accessToken,
          schema: invitationResendResponseSchema,
        }),
      revoke: (
        invitationId: string,
        context: AuthenticatedContext,
      ): Promise<InvitationRevokeResponse> =>
        client.request({
          method: "POST",
          path: `/invitations/${encodePathSegment(invitationId)}/revoke`,
          accessToken: context.accessToken,
          schema: invitationRevokeResponseSchema,
        }),
      accept: (
        invitationId: string,
        input: InvitationAcceptRequest,
        context: OptionalAuthenticatedContext = {},
      ): Promise<InvitationAcceptResponse> =>
        client.request({
          method: "POST",
          path: `/invitations/${encodePathSegment(invitationId)}/accept`,
          body: input,
          accessToken: context.accessToken,
          schema: invitationAcceptResponseSchema,
        }),
    },
  } as const;
}

export type ApiEndpoints = ReturnType<typeof createApiEndpoints>;

let defaultEndpoints: ApiEndpoints | undefined;

export function getApiEndpoints(): ApiEndpoints {
  defaultEndpoints ??= createApiEndpoints(getApiClient());
  return defaultEndpoints;
}
