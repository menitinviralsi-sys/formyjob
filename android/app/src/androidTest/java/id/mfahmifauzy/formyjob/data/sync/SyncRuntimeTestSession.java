package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;
import android.content.SharedPreferences;

public final class SyncRuntimeTestSession {
    public static final String PREFERENCES_NAME = "sync_runtime_test_session";
    private static final String KEY_USER_ID = "user_id";
    private static final String KEY_ACCESS_TOKEN = "access_token";
    private static final String KEY_REFRESH_TOKEN = "refresh_token";
    private static final String KEY_LAST_SYNC = "last_sync";
    private static final String TOKEN_PREFIX = "tuntas-test-access:";

    private final SharedPreferences preferences;
    private final String storagePackageName;
    private int tokenVersion;

    public SyncRuntimeTestSession(Context testContext, String targetPackageName) {
        if (testContext.getPackageName().equals(targetPackageName)) {
            throw new IllegalArgumentException(
                    "Runtime test preferences must use the instrumentation package."
            );
        }
        storagePackageName = testContext.getPackageName();
        preferences = testContext.getSharedPreferences(
                PREFERENCES_NAME,
                Context.MODE_PRIVATE
        );
        commit(preferences.edit().clear());
    }

    public void signInAs(String userId) {
        tokenVersion = 0;
        commit(preferences.edit()
                .putString(KEY_USER_ID, userId)
                .putString(KEY_ACCESS_TOKEN, accessTokenFor(userId))
                .putString(KEY_REFRESH_TOKEN, "tuntas-test-refresh:" + userId)
        );
    }

    public void switchTo(String userId) {
        signInAs(userId);
    }

    public void rotateAccessToken() {
        String userId = getCurrentUserId();
        if (userId == null) {
            throw new IllegalStateException("Cannot rotate a signed-out test session.");
        }
        tokenVersion++;
        commit(preferences.edit()
                .putString(KEY_ACCESS_TOKEN, accessTokenFor(userId))
        );
    }

    public void signOut() {
        tokenVersion = 0;
        commit(preferences.edit().clear());
    }

    public String getCurrentUserId() {
        return preferences.getString(KEY_USER_ID, null);
    }

    public String getStoragePackageName() {
        return storagePackageName;
    }

    public String getAccessToken() {
        return preferences.getString(KEY_ACCESS_TOKEN, null);
    }

    public String getRefreshToken() {
        return preferences.getString(KEY_REFRESH_TOKEN, null);
    }

    public void recordLastSyncMillis(long timestampMillis) {
        commit(preferences.edit().putLong(KEY_LAST_SYNC, timestampMillis));
    }

    public long getLastSyncMillis() {
        return preferences.getLong(KEY_LAST_SYNC, 0L);
    }

    public String userIdForAuthorization(String authorizationHeader) {
        if (authorizationHeader == null
                || !authorizationHeader.startsWith("Bearer " + TOKEN_PREFIX)) {
            return null;
        }
        String token = authorizationHeader.substring("Bearer ".length());
        int accountEnd = token.lastIndexOf(':');
        if (accountEnd <= TOKEN_PREFIX.length()) {
            return null;
        }
        return token.substring(TOKEN_PREFIX.length(), accountEnd);
    }

    public void clear() {
        tokenVersion = 0;
        commit(preferences.edit().clear());
    }

    private String accessTokenFor(String userId) {
        return TOKEN_PREFIX + userId + ":" + tokenVersion;
    }

    private void commit(SharedPreferences.Editor editor) {
        if (!editor.commit()) {
            throw new IllegalStateException("Could not update isolated runtime preferences.");
        }
    }
}
