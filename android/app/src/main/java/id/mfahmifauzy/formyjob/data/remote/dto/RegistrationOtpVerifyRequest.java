package id.mfahmifauzy.formyjob.data.remote.dto;

public class RegistrationOtpVerifyRequest {
    public String email;
    public String otp;

    public RegistrationOtpVerifyRequest(String email, String otp) {
        this.email = email;
        this.otp = otp;
    }
}
