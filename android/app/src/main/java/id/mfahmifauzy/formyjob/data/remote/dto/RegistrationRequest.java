package id.mfahmifauzy.formyjob.data.remote.dto;

public class RegistrationRequest {
    public String email;
    public String otp;
    public String password;
    public String confirm_password;

    public RegistrationRequest(
            String email,
            String otp,
            String password,
            String confirmPassword
    ) {
        this.email = email;
        this.otp = otp;
        this.password = password;
        this.confirm_password = confirmPassword;
    }
}
