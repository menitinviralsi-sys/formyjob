package id.mfahmifauzy.formyjob.core.network;

import android.text.TextUtils;

import androidx.annotation.Nullable;

import id.mfahmifauzy.formyjob.core.security.TokenVault;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.RefreshRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TokenResponse;
import okhttp3.Authenticator;
import okhttp3.Request;
import okhttp3.Response;
import okhttp3.Route;
import retrofit2.Call;

public class RefreshAuthenticator implements Authenticator {
    private final Object refreshLock = new Object();
    private final TokenVault tokenVault;
    private final TuntasApi refreshApi;

    public RefreshAuthenticator(TokenVault tokenVault, TuntasApi refreshApi) {
        this.tokenVault = tokenVault;
        this.refreshApi = refreshApi;
    }

    @Nullable
    @Override
    public Request authenticate(Route route, Response response) {
        synchronized (refreshLock) {
            String refreshToken = tokenVault.getRefreshToken();
            if (TextUtils.isEmpty(refreshToken)) {
                tokenVault.clear();
                return null;
            }

            String failedAccessToken = null;
            String authorization = response.request().header("Authorization");
            if (authorization != null && authorization.startsWith("Bearer ")) {
                failedAccessToken = authorization.substring("Bearer ".length());
            }
            String currentAccessToken = tokenVault.getAccessToken();
            if (!TextUtils.isEmpty(failedAccessToken)
                    && !TextUtils.isEmpty(currentAccessToken)
                    && !failedAccessToken.equals(currentAccessToken)) {
                return response.request().newBuilder()
                        .header("Authorization", "Bearer " + currentAccessToken)
                        .build();
            }

            try {
                Call<TokenResponse> call = refreshApi.refresh(new RefreshRequest(refreshToken));
                retrofit2.Response<TokenResponse> refreshResponse = call.execute();
                if (!refreshResponse.isSuccessful() || refreshResponse.body() == null) {
                    tokenVault.clear();
                    return null;
                }
                TokenResponse body = refreshResponse.body();
                if (TextUtils.isEmpty(body.access_token) || TextUtils.isEmpty(body.refresh_token)) {
                    tokenVault.clear();
                    return null;
                }
                tokenVault.saveTokens(body.access_token, body.refresh_token);
                return response.request().newBuilder()
                        .header("Authorization", "Bearer " + body.access_token)
                        .build();
            } catch (Exception exception) {
                return null;
            }
        }
    }
}
