package id.mfahmifauzy.formyjob.core.network;

import android.text.TextUtils;

import java.io.IOException;

import id.mfahmifauzy.formyjob.core.security.TokenVault;
import okhttp3.Interceptor;
import okhttp3.Request;
import okhttp3.Response;

public class AuthInterceptor implements Interceptor {
    private final TokenVault tokenVault;

    public AuthInterceptor(TokenVault tokenVault) {
        this.tokenVault = tokenVault;
    }

    @Override
    public Response intercept(Chain chain) throws IOException {
        Request request = chain.request();
        String accessToken = tokenVault.getAccessToken();
        if (TextUtils.isEmpty(accessToken) || request.url().encodedPath().endsWith("/auth/login")
                || request.url().encodedPath().endsWith("/auth/refresh")) {
            return chain.proceed(request);
        }
        return chain.proceed(request.newBuilder()
                .header("Authorization", "Bearer " + accessToken)
                .build());
    }
}
