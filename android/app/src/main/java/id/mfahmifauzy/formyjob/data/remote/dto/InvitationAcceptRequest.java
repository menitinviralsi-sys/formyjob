package id.mfahmifauzy.formyjob.data.remote.dto;

public class InvitationAcceptRequest {
    public String email;
    public String password;
    public String confirm_password;
    public String grant_id;

    public InvitationAcceptRequest(
            String email,
            String password,
            String confirmPassword
    ) {
        this(email, password, confirmPassword, null);
    }

    public InvitationAcceptRequest(
            String email,
            String password,
            String confirmPassword,
            String grantId
    ) {
        this.email = email;
        this.password = password;
        this.confirm_password = confirmPassword;
        this.grant_id = grantId;
    }
}
