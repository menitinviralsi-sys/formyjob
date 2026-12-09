package id.mfahmifauzy.formyjob.data.remote.dto;

public class InvitationDto {
    public String id;
    public String email_normalized;
    public String invitation_type;
    public String global_role;
    public String workspace_role;
    public String team_workspace_id;
    public String status;
    public String expires_at;
    public int resend_count;
    public String last_sent_at;
    public String accepted_at;
    public String revoked_at;
    public String inviter_organization_position;
    public String target_organization_position;
    public String supervisor_user_id;
}
