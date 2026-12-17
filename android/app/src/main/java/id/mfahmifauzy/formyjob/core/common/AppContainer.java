package id.mfahmifauzy.formyjob.core.common;

import android.content.Context;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

import id.mfahmifauzy.formyjob.core.network.NetworkStateLiveData;
import id.mfahmifauzy.formyjob.core.network.TuntasApiClient;
import id.mfahmifauzy.formyjob.core.update.AndroidApkPackageReader;
import id.mfahmifauzy.formyjob.core.update.AndroidInstalledAppVersionProvider;
import id.mfahmifauzy.formyjob.core.update.ApkUpdateDownloader;
import id.mfahmifauzy.formyjob.core.update.DownloadUpdateUseCase;
import id.mfahmifauzy.formyjob.core.update.InstalledAppVersionProvider;
import id.mfahmifauzy.formyjob.core.update.InstallerProtectionRegistry;
import id.mfahmifauzy.formyjob.core.update.UpdateConstants;
import id.mfahmifauzy.formyjob.core.update.UpdateStorageManager;
import id.mfahmifauzy.formyjob.core.security.TokenVault;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.repository.AppUpdateRepository;
import id.mfahmifauzy.formyjob.data.repository.SessionRepository;
import id.mfahmifauzy.formyjob.data.repository.WorkspaceRepository;
import id.mfahmifauzy.formyjob.data.repository.MatterRepository;
import id.mfahmifauzy.formyjob.data.repository.TaskRepository;
import id.mfahmifauzy.formyjob.data.repository.FollowUpRepository;
import id.mfahmifauzy.formyjob.data.repository.InvitationRepository;
import id.mfahmifauzy.formyjob.data.repository.SyncRepository;
import id.mfahmifauzy.formyjob.data.repository.SyncConflictRepository;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.sync.SyncScheduler;
import id.mfahmifauzy.formyjob.data.sync.SyncWorkerDependencies;
import id.mfahmifauzy.formyjob.domain.usecase.CheckAppUpdateUseCase;
import id.mfahmifauzy.formyjob.feature.update.AppUpdateCoordinator;

public class AppContainer implements SyncWorkerDependencies {
    private final TokenVault tokenVault;
    private final TuntasDatabase database;
    private final AppPreferences appPreferences;
    private final ExecutorService executor;
    private final NetworkStateLiveData networkState;
    private final SessionRepository sessionRepository;
    private final WorkspaceRepository workspaceRepository;
    private final MatterRepository matterRepository;
    private final TaskRepository taskRepository;
    private final FollowUpRepository followUpRepository;
    private final InvitationRepository invitationRepository;
    private final SyncRepository syncRepository;
    private final SyncConflictRepository syncConflictRepository;
    private final TuntasApi syncApi;
    private final SyncScheduler syncScheduler;
    private final AppError configurationError;
    private final AppUpdateCoordinator appUpdateCoordinator;
    private final InstallerProtectionRegistry installerProtectionRegistry;

    public AppContainer(Context context) {
        tokenVault = new TokenVault(context);
        database = TuntasDatabase.getInstance(context);
        appPreferences = new AppPreferences(context);
        executor = Executors.newFixedThreadPool(3);
        networkState = new NetworkStateLiveData(context);
        syncScheduler = new SyncScheduler(context);
        syncRepository = new SyncRepository(database, syncScheduler);
        File updatesDirectory = new File(
                context.getFilesDir(),
                UpdateConstants.UPDATE_FILES_DIRECTORY
        );
        installerProtectionRegistry = new InstallerProtectionRegistry(updatesDirectory);

        TuntasApiClient apiClient = null;
        AppError error = null;
        try {
            apiClient = new TuntasApiClient(context, tokenVault);
        } catch (AppError appError) {
            error = appError;
        }
        configurationError = error;
        if (apiClient == null) {
            appUpdateCoordinator = new AppUpdateCoordinator(null, null, executor);
            syncApi = null;
            sessionRepository = null;
            workspaceRepository = null;
            matterRepository = null;
            taskRepository = null;
            followUpRepository = null;
            invitationRepository = null;
            syncConflictRepository = null;
        } else {
            syncApi = apiClient.getApi();
            CheckAppUpdateUseCase checkUpdateUseCase = new CheckAppUpdateUseCase(
                    new AppUpdateRepository(apiClient.getRefreshApi())
            );
            InstalledAppVersionProvider installedAppVersionProvider =
                    new AndroidInstalledAppVersionProvider(context);
            UpdateStorageManager storageManager = new UpdateStorageManager(
                    installerProtectionRegistry
            );
            DownloadUpdateUseCase downloadUpdateUseCase = new DownloadUpdateUseCase(
                    new ApkUpdateDownloader(apiClient.getPublicHttpClient()),
                    new AndroidApkPackageReader(context),
                    updatesDirectory,
                    android.os.Build.VERSION.SDK_INT,
                    storageManager,
                    installedAppVersionProvider
            );
            appUpdateCoordinator = new AppUpdateCoordinator(
                    checkUpdateUseCase,
                    downloadUpdateUseCase,
                    executor
            );
            sessionRepository = new SessionRepository(
                    apiClient.getApi(),
                    database,
                    tokenVault,
                    appPreferences,
                    syncScheduler
            );
            workspaceRepository = new WorkspaceRepository(
                    apiClient.getApi(),
                    database,
                    appPreferences
            );
            matterRepository = new MatterRepository(
                    apiClient.getApi(),
                    database,
                    appPreferences,
                    syncScheduler
            );
            taskRepository = new TaskRepository(
                    apiClient.getApi(),
                    database,
                    appPreferences,
                    syncScheduler
            );
            followUpRepository = new FollowUpRepository(
                    apiClient.getApi(),
                    database,
                    appPreferences,
                    syncScheduler
            );
            invitationRepository =
                    new InvitationRepository(apiClient.getApi());
            syncConflictRepository = new SyncConflictRepository(
                    apiClient.getApi(),
                    database,
                    matterRepository,
                    taskRepository,
                    followUpRepository
            );
        }
    }

    public TokenVault getTokenVault() {
        return tokenVault;
    }

    public TuntasDatabase getDatabase() {
        return database;
    }

    public AppPreferences getAppPreferences() {
        return appPreferences;
    }

    public ExecutorService getExecutor() {
        return executor;
    }

    public NetworkStateLiveData getNetworkState() {
        return networkState;
    }

    public SessionRepository getSessionRepository() {
        return sessionRepository;
    }

    public WorkspaceRepository getWorkspaceRepository() {
        return workspaceRepository;
    }

    public MatterRepository getMatterRepository() {
        return matterRepository;
    }

    public TaskRepository getTaskRepository() {
        return taskRepository;
    }

    public FollowUpRepository getFollowUpRepository() {
        return followUpRepository;
    }

    public InvitationRepository getInvitationRepository() {
        return invitationRepository;
    }

    public TuntasApi getSyncApi() {
        return syncApi;
    }

    public SyncScheduler getSyncScheduler() {
        return syncScheduler;
    }

    public SyncRepository getSyncRepository() {
        return syncRepository;
    }

    public SyncConflictRepository getSyncConflictRepository() {
        return syncConflictRepository;
    }

    public AppError getConfigurationError() {
        return configurationError;
    }

    public AppUpdateCoordinator getAppUpdateCoordinator() {
        return appUpdateCoordinator;
    }

    public InstallerProtectionRegistry getInstallerProtectionRegistry() {
        return installerProtectionRegistry;
    }

    @Override
    public String getCurrentUserId() {
        CachedUserEntity user = database.userDao().getNow();
        return user == null ? null : user.id;
    }

    @Override
    public long currentTimeMillis() {
        return System.currentTimeMillis();
    }

    @Override
    public void recordSuccessfulSync(long timestampMillis) {
        appPreferences.setLastSyncMillis(timestampMillis);
    }

}
