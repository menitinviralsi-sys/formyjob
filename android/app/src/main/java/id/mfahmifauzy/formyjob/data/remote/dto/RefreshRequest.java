package id.mfahmifauzy.formyjob.data.remote.dto;

public class RefreshRequest {
    public String refresh_token;

    public RefreshRequest(String refreshToken) {
        this.refresh_token = refreshToken;
    }
}
