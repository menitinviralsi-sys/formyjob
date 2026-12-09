package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;

import androidx.annotation.NonNull;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import okhttp3.OkHttpClient;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

public final class SyncRuntimeWorkerTestDependencies implements SyncWorkerDependencies {
    private final TuntasDatabase database;
    private final SyncWorkScheduler syncScheduler;
    private final SyncRuntimeTestSession session;
    private final AtomicLong clock;
    private final TuntasApi syncApi;
    private final String syncApiBaseUrl;
    private final AtomicInteger claimCount = new AtomicInteger();
    private final List<String> claimedOperationIds =
            Collections.synchronizedList(new ArrayList<>());
    private volatile CountDownLatch claimObserved;
    private volatile CountDownLatch continueAfterClaim;

    public SyncRuntimeWorkerTestDependencies(
            @NonNull Context testContext,
            @NonNull TuntasDatabase database,
            @NonNull SyncRuntimeTestSession session,
            @NonNull SyncRuntimeHttpHarness server,
            long initialTimeMillis,
            @NonNull SyncWorkScheduler syncScheduler
    ) throws IOException {
        this.database = database;
        this.syncScheduler = syncScheduler;
        this.session = session;
        this.clock = new AtomicLong(initialTimeMillis);
        syncApiBaseUrl = server.startAndGetBaseUrl();
        OkHttpClient client = new OkHttpClient.Builder()
                .addInterceptor(chain -> {
                    okhttp3.Request original = chain.request();
                    String accessToken = session.getAccessToken();
                    okhttp3.Request.Builder request = original.newBuilder();
                    if (accessToken == null) {
                        request.removeHeader("Authorization");
                    } else {
                        request.header("Authorization", "Bearer " + accessToken);
                    }
                    return chain.proceed(request.build());
                })
                .build();
        syncApi = new Retrofit.Builder()
                .baseUrl(syncApiBaseUrl)
                .client(client)
                .addConverterFactory(GsonConverterFactory.create())
                .build()
                .create(TuntasApi.class);
    }

    @Override
    public TuntasApi getSyncApi() {
        return syncApi;
    }

    public String getSyncApiBaseUrl() {
        return syncApiBaseUrl;
    }

    @Override
    public TuntasDatabase getDatabase() {
        return database;
    }

    @Override
    public SyncWorkScheduler getSyncScheduler() {
        return syncScheduler;
    }

    @Override
    public String getCurrentUserId() {
        return session.getCurrentUserId();
    }

    @Override
    public long currentTimeMillis() {
        return clock.get();
    }

    @Override
    public void recordSuccessfulSync(long timestampMillis) {
        session.recordLastSyncMillis(timestampMillis);
    }

    @Override
    public void onOperationClaimed(String operationId) throws InterruptedException {
        claimedOperationIds.add(operationId);
        int claimNumber = claimCount.getAndIncrement();
        CountDownLatch observed = claimObserved;
        CountDownLatch resume = continueAfterClaim;
        if (claimNumber == 0 && observed != null && resume != null) {
            observed.countDown();
            if (!resume.await(30, TimeUnit.SECONDS)) {
                throw new IllegalStateException("Timed out waiting to release claimed worker.");
            }
        }
    }

    public void setCurrentTimeMillis(long timestampMillis) {
        clock.set(timestampMillis);
    }

    public void blockAfterClaim(CountDownLatch observed, CountDownLatch resume) {
        claimObserved = observed;
        continueAfterClaim = resume;
    }

    public void releaseAfterClaim() {
        CountDownLatch resume = continueAfterClaim;
        if (resume != null) {
            resume.countDown();
        }
        claimObserved = null;
        continueAfterClaim = null;
    }

    public List<String> getClaimedOperationIds() {
        synchronized (claimedOperationIds) {
            return new ArrayList<>(claimedOperationIds);
        }
    }
}
