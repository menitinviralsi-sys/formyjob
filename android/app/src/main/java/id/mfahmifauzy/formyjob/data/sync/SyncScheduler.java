package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;

import androidx.work.Constraints;
import androidx.work.Data;
import androidx.work.ExistingWorkPolicy;
import androidx.work.NetworkType;
import androidx.work.OneTimeWorkRequest;
import androidx.work.WorkManager;

import java.util.concurrent.TimeUnit;

public final class SyncScheduler implements SyncWorkScheduler {
    private static final String WORK_PREFIX = "tuntas-sync-";
    private static final String INPUT_CLIENT_USER_ID = "client_user_id";

    private final Context applicationContext;

    public SyncScheduler(Context context) {
        applicationContext = context.getApplicationContext();
    }

    @Override
    public void schedule(String clientUserId) {
        schedule(clientUserId, 0L);
    }

    @Override
    public void schedule(String clientUserId, long initialDelayMillis) {
        if (clientUserId == null || clientUserId.trim().isEmpty()) {
            throw new IllegalArgumentException("Client user ID is required for sync work");
        }
        Constraints constraints = new Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build();
        OneTimeWorkRequest request = new OneTimeWorkRequest.Builder(SyncWorker.class)
                .setInputData(new Data.Builder()
                        .putString(INPUT_CLIENT_USER_ID, clientUserId)
                        .build())
                .setConstraints(constraints)
                .setInitialDelay(Math.max(0L, initialDelayMillis), TimeUnit.MILLISECONDS)
                .build();
        WorkManager.getInstance(applicationContext).enqueueUniqueWork(
                WORK_PREFIX + clientUserId,
                ExistingWorkPolicy.APPEND_OR_REPLACE,
                request
        );
    }

    static String getClientUserId(Data inputData) {
        return inputData.getString(INPUT_CLIENT_USER_ID);
    }
}
