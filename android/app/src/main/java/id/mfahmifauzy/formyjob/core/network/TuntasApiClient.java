package id.mfahmifauzy.formyjob.core.network;

import android.content.Context;
import android.net.Uri;
import android.text.TextUtils;

import java.util.concurrent.TimeUnit;

import id.mfahmifauzy.formyjob.BuildConfig;
import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.security.TokenVault;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import okhttp3.OkHttpClient;
import okhttp3.logging.HttpLoggingInterceptor;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

public class TuntasApiClient {
    private final TuntasApi api;
    private final TuntasApi refreshApi;
    private final OkHttpClient publicHttpClient;

    public TuntasApiClient(Context context, TokenVault tokenVault) throws AppError {
        String baseUrl = BuildConfig.API_BASE_URL;
        if (TextUtils.isEmpty(baseUrl)) {
            throw new AppError(AppError.Kind.CONFIGURATION,
                    "URL API belum dikonfigurasi.");
        }
        Uri uri = Uri.parse(baseUrl);
        if (!("http".equalsIgnoreCase(uri.getScheme()) || "https".equalsIgnoreCase(uri.getScheme()))
                || TextUtils.isEmpty(uri.getHost())) {
            throw new AppError(AppError.Kind.CONFIGURATION,
                    "Konfigurasi URL API tidak valid.");
        }
        if (!baseUrl.endsWith("/")) {
            baseUrl = baseUrl + "/";
        }

        OkHttpClient.Builder refreshBuilder = new OkHttpClient.Builder()
                .connectTimeout(15, TimeUnit.SECONDS)
                .readTimeout(20, TimeUnit.SECONDS)
                .writeTimeout(20, TimeUnit.SECONDS);
        if (BuildConfig.DEBUG) {
            HttpLoggingInterceptor logging = new HttpLoggingInterceptor();
            logging.setLevel(HttpLoggingInterceptor.Level.BASIC);
            refreshBuilder.addInterceptor(logging);
        }
        publicHttpClient = refreshBuilder.build();
        Retrofit refreshRetrofit = new Retrofit.Builder()
                .baseUrl(baseUrl)
                .client(publicHttpClient)
                .addConverterFactory(GsonConverterFactory.create())
                .build();
        refreshApi = refreshRetrofit.create(TuntasApi.class);

        OkHttpClient.Builder clientBuilder = new OkHttpClient.Builder()
                .connectTimeout(15, TimeUnit.SECONDS)
                .readTimeout(20, TimeUnit.SECONDS)
                .writeTimeout(20, TimeUnit.SECONDS)
                .addInterceptor(new AuthInterceptor(tokenVault))
                .authenticator(new RefreshAuthenticator(tokenVault, refreshApi));
        if (BuildConfig.DEBUG) {
            HttpLoggingInterceptor logging = new HttpLoggingInterceptor();
            logging.setLevel(HttpLoggingInterceptor.Level.BASIC);
            clientBuilder.addInterceptor(logging);
        }
        Retrofit retrofit = new Retrofit.Builder()
                .baseUrl(baseUrl)
                .client(clientBuilder.build())
                .addConverterFactory(GsonConverterFactory.create())
                .build();
        api = retrofit.create(TuntasApi.class);
    }

    public TuntasApi getApi() {
        return api;
    }

    public TuntasApi getRefreshApi() {
        return refreshApi;
    }

    public OkHttpClient getPublicHttpClient() {
        return publicHttpClient;
    }
}
