package id.mfahmifauzy.formyjob.core.security;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.security.crypto.EncryptedSharedPreferences;
import androidx.security.crypto.MasterKey;

import java.io.IOException;

public class TokenVault {
    private static final String FILE_NAME = "tuntas_secure_session";
    private static final String KEY_ACCESS_TOKEN = "access_token";
    private static final String KEY_REFRESH_TOKEN = "refresh_token";

    private final SharedPreferences preferences;

    public TokenVault(Context context) {
        SharedPreferences created = null;
        try {
            MasterKey masterKey = new MasterKey.Builder(context)
                    .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
                    .build();
            created = EncryptedSharedPreferences.create(
                    context,
                    FILE_NAME,
                    masterKey,
                    EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
                    EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
            );
        } catch (Exception ignored) {
            // Corrupted storage or a missing key is handled as an empty session.
        }
        preferences = created;
    }

    public synchronized void saveTokens(String accessToken, String refreshToken) {
        if (preferences == null) {
            return;
        }
        SharedPreferences.Editor editor = preferences.edit();
        if (accessToken == null) {
            editor.remove(KEY_ACCESS_TOKEN);
        } else {
            editor.putString(KEY_ACCESS_TOKEN, accessToken);
        }
        if (refreshToken == null) {
            editor.remove(KEY_REFRESH_TOKEN);
        } else {
            editor.putString(KEY_REFRESH_TOKEN, refreshToken);
        }
        editor.apply();
    }

    public synchronized void saveAccessTokenOnly(String accessToken) {
        if (preferences == null) {
            return;
        }
        preferences.edit()
                .putString(KEY_ACCESS_TOKEN, accessToken)
                .remove(KEY_REFRESH_TOKEN)
                .apply();
    }

    public synchronized String getAccessToken() {
        return preferences == null ? null : preferences.getString(KEY_ACCESS_TOKEN, null);
    }

    public synchronized String getRefreshToken() {
        return preferences == null ? null : preferences.getString(KEY_REFRESH_TOKEN, null);
    }

    public synchronized boolean hasSession() {
        return getAccessToken() != null || getRefreshToken() != null;
    }

    public synchronized void clear() {
        if (preferences != null) {
            preferences.edit().clear().apply();
        }
    }

    public boolean hasEncryptedStorage() {
        return preferences != null;
    }
}
