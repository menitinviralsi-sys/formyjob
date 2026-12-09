package id.mfahmifauzy.formyjob.data.remote.dto;

public class LogoutRequest {
    public String refresh_token;

    public LogoutRequest(String refreshToken) {
        this.refresh_token = refreshToken;
    }
}
