package id.mfahmifauzy.formyjob.core.common;

import android.content.Context;
import android.content.SharedPreferences;

public class AppPreferences {
    private static final String FILE_NAME = "tuntas_app_preferences";
    private static final String KEY_ACTIVE_WORKSPACE = "active_workspace_uuid";
    private static final String KEY_LAST_SYNC = "last_sync_millis";

    private final SharedPreferences preferences;

    public AppPreferences(Context context) {
        preferences = context.getSharedPreferences(FILE_NAME, Context.MODE_PRIVATE);
    }

    public String getActiveWorkspaceId() {
        return preferences.getString(KEY_ACTIVE_WORKSPACE, null);
    }

    public void setActiveWorkspaceId(String workspaceId) {
        if (workspaceId == null) {
            preferences.edit().remove(KEY_ACTIVE_WORKSPACE).apply();
        } else {
            preferences.edit().putString(KEY_ACTIVE_WORKSPACE, workspaceId).apply();
        }
    }

    public long getLastSyncMillis() {
        return preferences.getLong(KEY_LAST_SYNC, 0L);
    }

    public void setLastSyncMillis(long millis) {
        preferences.edit().putLong(KEY_LAST_SYNC, millis).apply();
    }

    public void clearWorkspaceSelection() {
        preferences.edit().remove(KEY_ACTIVE_WORKSPACE).apply();
    }
}
