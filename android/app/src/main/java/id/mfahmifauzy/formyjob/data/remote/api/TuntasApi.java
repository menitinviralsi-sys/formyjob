package id.mfahmifauzy.formyjob.data.remote.api;

import java.util.List;

import id.mfahmifauzy.formyjob.data.remote.dto.AndroidReleaseDto;
import id.mfahmifauzy.formyjob.data.remote.dto.LoginRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.LogoutRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RefreshRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TokenResponse;
import id.mfahmifauzy.formyjob.data.remote.dto.UserDto;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceDetailDto;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterUpdateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterRestoreRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterTimelineDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskUpdateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpDto;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpUpdateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncMutationAcknowledgementDto;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncConflictDto;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncConflictResolutionRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MembershipDto;
import id.mfahmifauzy.formyjob.data.remote.dto.OrganizationPositionDto;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpVerifyRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationResponse;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationAcceptRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpVerifyRequest;
import okhttp3.ResponseBody;
import retrofit2.Call;
import retrofit2.http.Body;
import retrofit2.http.GET;
import retrofit2.http.POST;
import retrofit2.http.PATCH;
import retrofit2.http.DELETE;
import retrofit2.http.Path;
import retrofit2.http.Query;

public interface TuntasApi {
    @GET("app-releases/android/latest")
    Call<AndroidReleaseDto> latestAndroidRelease();

    @POST("workspaces")
    Call<WorkspaceDetailDto> createOrganization(
            @Body WorkspaceCreateRequest request
    );

    @GET("sync/conflicts")
    Call<List<SyncConflictDto>> syncConflicts(
            @Query("resolution_status") String resolutionStatus
    );

    @GET("sync/conflicts/{conflict_id}")
    Call<SyncConflictDto> syncConflict(
            @Path("conflict_id") String conflictId
    );

    @POST("sync/conflicts/{conflict_id}/resolve")
    Call<SyncConflictDto> resolveSyncConflict(
            @Path("conflict_id") String conflictId,
            @Body SyncConflictResolutionRequest request
    );

    @POST("auth/login")
    Call<TokenResponse> login(@Body LoginRequest request);

    @POST("auth/refresh")
    Call<TokenResponse> refresh(@Body RefreshRequest request);

    @POST("auth/logout")
    Call<ResponseBody> logout(@Body LogoutRequest request);

    @GET("auth/me")
    Call<UserDto> me();

    @GET("workspaces")
    Call<List<WorkspaceDto>> workspaces();

    @GET("workspaces/{workspace_id}")
    Call<WorkspaceDetailDto> workspaceDetail(@Path("workspace_id") String workspaceId);

    @GET("workspaces/{workspace_id}/organization-position")
    Call<OrganizationPositionDto> organizationPosition(
            @Path("workspace_id") String workspaceId
    );

    @GET("workspaces/{workspace_id}/matters")
    Call<List<MatterDto>> matters(
            @Path("workspace_id") String workspaceId,
            @Query("limit") Integer limit,
            @Query("offset") Integer offset,
            @Query("status") String status,
            @Query("priority") String priority,
            @Query("category") String category,
            @Query("owner_user_id") String ownerUserId,
            @Query("search") String search
    );

    @POST("workspaces/{workspace_id}/matters")
    Call<MatterDto> createMatter(
            @Path("workspace_id") String workspaceId,
            @Body MatterCreateRequest request
    );

    @GET("matters/{matter_id}")
    Call<MatterDto> matterDetail(@Path("matter_id") String matterId);

    @PATCH("matters/{matter_id}")
    Call<MatterDto> updateMatter(
            @Path("matter_id") String matterId,
            @Body MatterUpdateRequest request
    );

    @DELETE("matters/{matter_id}")
    Call<SyncMutationAcknowledgementDto> deleteMatter(
            @Path("matter_id") String matterId,
            @Query("operation_id") String operationId,
            @Query("base_revision") int baseRevision
    );

    @POST("matters/{matter_id}/restore")
    Call<MatterDto> restoreMatter(
            @Path("matter_id") String matterId,
            @Body MatterRestoreRequest request
    );

    @GET("matters/{matter_id}/timeline")
    Call<List<MatterTimelineDto>> matterTimeline(
            @Path("matter_id") String matterId,
            @Query("limit") Integer limit,
            @Query("offset") Integer offset
    );

    @GET("workspaces/{workspace_id}/members")
    Call<List<MembershipDto>> workspaceMembers(
            @Path("workspace_id") String workspaceId,
            @Query("limit") Integer limit,
            @Query("offset") Integer offset
    );

    @GET("matters/{matter_id}/tasks")
    Call<List<TaskDto>> tasks(
            @Path("matter_id") String matterId,
            @Query("limit") Integer limit,
            @Query("offset") Integer offset,
            @Query("status") String status,
            @Query("assignee_user_id") String assigneeUserId,
            @Query("due_before") String dueBefore,
            @Query("due_after") String dueAfter,
            @Query("search") String search
    );

    @POST("matters/{matter_id}/tasks")
    Call<TaskDto> createTask(
            @Path("matter_id") String matterId,
            @Body TaskCreateRequest request
    );

    @GET("tasks/{task_id}")
    Call<TaskDto> taskDetail(@Path("task_id") String taskId);

    @PATCH("tasks/{task_id}")
    Call<TaskDto> updateTask(
            @Path("task_id") String taskId,
            @Body TaskUpdateRequest request
    );

    @DELETE("tasks/{task_id}")
    Call<SyncMutationAcknowledgementDto> deleteTask(
            @Path("task_id") String taskId,
            @Query("operation_id") String operationId,
            @Query("base_revision") int baseRevision
    );

    @POST("tasks/{task_id}/restore")
    Call<TaskDto> restoreTask(
            @Path("task_id") String taskId,
            @Query("operation_id") String operationId
    );

    @GET("matters/{matter_id}/follow-ups")
    Call<List<FollowUpDto>> followUps(
            @Path("matter_id") String matterId,
            @Query("limit") Integer limit,
            @Query("offset") Integer offset,
            @Query("status") String status,
            @Query("owner_user_id") String ownerUserId,
            @Query("task_id") String taskId,
            @Query("due_before") String dueBefore,
            @Query("due_after") String dueAfter,
            @Query("overdue") Boolean overdue,
            @Query("upcoming") Boolean upcoming,
            @Query("search") String search
    );

    @POST("matters/{matter_id}/follow-ups")
    Call<FollowUpDto> createFollowUp(
            @Path("matter_id") String matterId,
            @Body FollowUpCreateRequest request
    );

    @GET("follow-ups/{follow_up_id}")
    Call<FollowUpDto> followUpDetail(@Path("follow_up_id") String followUpId);

    @PATCH("follow-ups/{follow_up_id}")
    Call<FollowUpDto> updateFollowUp(
            @Path("follow_up_id") String followUpId,
            @Body FollowUpUpdateRequest request
    );

    @DELETE("follow-ups/{follow_up_id}")
    Call<SyncMutationAcknowledgementDto> deleteFollowUp(
            @Path("follow_up_id") String followUpId,
            @Query("operation_id") String operationId,
            @Query("base_revision") int baseRevision
    );

    @POST("follow-ups/{follow_up_id}/restore")
    Call<FollowUpDto> restoreFollowUp(
            @Path("follow_up_id") String followUpId,
            @Query("operation_id") String operationId
    );

    @POST("registration/otp/request")
    Call<okhttp3.ResponseBody> requestRegistrationOtp(
            @Body RegistrationOtpRequest request
    );

    @POST("registration/otp/verify")
    Call<okhttp3.ResponseBody> verifyRegistrationOtp(
            @Body RegistrationOtpVerifyRequest request
    );

    @POST("registration/account")
    Call<RegistrationResponse> registerAccount(
            @Body RegistrationRequest request
    );

    @POST("invitations")
    Call<InvitationDto> createInvitation(
            @Query("invitation_type") String invitationType,
            @Body InvitationCreateRequest request
    );

    @GET("invitations")
    Call<List<InvitationDto>> listInvitations(
            @Query("invitation_type") String invitationType
    );

    @POST("invitations/{invitation_id}/resend")
    Call<okhttp3.ResponseBody> resendInvitation(
            @Path("invitation_id") String invitationId
    );

    @POST("invitations/{invitation_id}/revoke")
    Call<okhttp3.ResponseBody> revokeInvitation(
            @Path("invitation_id") String invitationId
    );

    @POST("invitations/{invitation_id}/accept")
    Call<okhttp3.ResponseBody> acceptInvitation(
            @Path("invitation_id") String invitationId,
            @Body InvitationAcceptRequest request
    );

    @POST("invitations/otp/request")
    Call<okhttp3.ResponseBody> requestInvitationOtp(
            @Body RegistrationOtpRequest request
    );

    @POST("invitations/otp/verify")
    Call<okhttp3.ResponseBody> verifyInvitationOtp(
            @Body RegistrationOtpVerifyRequest request
    );

    @GET("invitations/available")
    Call<List<InvitationDto>> availableInvitations(
            @Query("email") String email,
            @Query("grant_id") String grantId
    );

    @GET("invitations/mine")
    Call<List<InvitationDto>> mineInvitations();

}
