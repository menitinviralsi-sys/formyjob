package id.mfahmifauzy.formyjob.data.repository;

import android.text.TextUtils;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.Transformations;

import java.util.ArrayList;
import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppPreferences;
import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.network.ApiErrorMapper;
import id.mfahmifauzy.formyjob.core.security.TokenVault;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.LoginRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.LogoutRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TokenResponse;
import id.mfahmifauzy.formyjob.data.remote.dto.UserDto;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceDto;
import id.mfahmifauzy.formyjob.data.sync.SyncScheduler;
import id.mfahmifauzy.formyjob.data.sync.SyncAccountGate;
import retrofit2.Response;

public class SessionRepository {
    public static class SessionSnapshot {
        public CachedUserEntity user;
        public List<CachedWorkspaceEntity> workspaces;
        public String activeWorkspaceId;

        public SessionSnapshot(CachedUserEntity user,
                               List<CachedWorkspaceEntity> workspaces,
                               String activeWorkspaceId) {
            this.user = user;
            this.workspaces = workspaces;
            this.activeWorkspaceId = activeWorkspaceId;
        }
    }

    public static class LogoutResult {
        public boolean serverRevoked;
        public LogoutResult(boolean serverRevoked) {
            this.serverRevoked = serverRevoked;
        }
    }

    private final TuntasApi api;
    private final TuntasDatabase database;
    private final TokenVault tokenVault;
    private final AppPreferences appPreferences;
    private final SyncScheduler syncScheduler;

    public SessionRepository(TuntasApi api, TuntasDatabase database,
                             TokenVault tokenVault,
                             AppPreferences appPreferences,
                             SyncScheduler syncScheduler) {
        this.api = api;
        this.database = database;
        this.tokenVault = tokenVault;
        this.appPreferences = appPreferences;
        this.syncScheduler = syncScheduler;
    }

    public LiveData<CachedUserEntity> observeCurrentUser() {
        return database.userDao().observeCurrentUser();
    }

    public LiveData<List<CachedWorkspaceEntity>> observeWorkspaces() {
        return database.workspaceDao().observeAll();
    }

    public LiveData<CachedWorkspaceEntity> observeActiveWorkspace() {
        String activeId = appPreferences.getActiveWorkspaceId();
        if (TextUtils.isEmpty(activeId)) {
            return Transformations.map(database.workspaceDao().observeAll(), workspaces -> {
                if (workspaces == null || workspaces.isEmpty()) {
                    return null;
                }
                return workspaces.get(0);
            });
        }
        return database.workspaceDao().observeById(activeId);
    }

    public SessionSnapshot login(String email, String password, boolean rememberSession)
            throws AppError {
        if (TextUtils.isEmpty(email) || TextUtils.isEmpty(password)) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Email dan password wajib diisi.");
        }
        SyncAccountGate.lockSessionChange();
        try {
            Response<TokenResponse> loginResponse =
                    api.login(new LoginRequest(email.trim(), password)).execute();
            if (!loginResponse.isSuccessful() || loginResponse.body() == null) {
                throw mapHttpError(loginResponse.code(), loginResponse);
            }
            TokenResponse token = loginResponse.body();
            if (TextUtils.isEmpty(token.access_token)) {
                throw new AppError(AppError.Kind.SERVER,
                        "Respons login tidak valid.");
            }
            if (rememberSession && !TextUtils.isEmpty(token.refresh_token)) {
                tokenVault.saveTokens(token.access_token, token.refresh_token);
            } else {
                tokenVault.saveAccessTokenOnly(token.access_token);
            }
            return refreshSession();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        } finally {
            SyncAccountGate.unlockSessionChange();
        }
    }

    public SessionSnapshot refreshSession() throws AppError {
        SyncAccountGate.lockSessionChange();
        try {
            Response<UserDto> meResponse = api.me().execute();
            if (!meResponse.isSuccessful() || meResponse.body() == null) {
                throw mapHttpError(meResponse.code(), meResponse);
            }
            Response<List<WorkspaceDto>> workspaceResponse = api.workspaces().execute();
            if (!workspaceResponse.isSuccessful() || workspaceResponse.body() == null) {
                throw mapHttpError(workspaceResponse.code(), workspaceResponse);
            }

            UserDto userDto = meResponse.body();
            List<WorkspaceDto> workspaceDtos = workspaceResponse.body();
            long now = System.currentTimeMillis();
            CachedUserEntity previousUser = database.userDao().getNow();
            boolean accountChanged = previousUser == null
                    || !userDto.id.equals(previousUser.id);
            if (accountChanged) {
                appPreferences.clearWorkspaceSelection();
            }

            CachedUserEntity user = new CachedUserEntity(
                    userDto.id,
                    userDto.email,
                    userDto.global_role,
                    userDto.account_status,
                    userDto.last_login_at,
                    now
            );
            database.runInTransaction(() -> {
                database.userDao().clear();
                database.userDao().upsert(user);
                database.workspaceDao().clear();
                if (accountChanged) {
                    database.matterDao().clear();
                    database.taskDao().clear();
                    database.followUpDao().clear();
                }
                List<CachedWorkspaceEntity> workspaceEntities =
                        new ArrayList<>();
                for (WorkspaceDto workspace : workspaceDtos) {
                    workspaceEntities.add(new CachedWorkspaceEntity(
                            workspace.id,
                            workspace.name,
                            workspace.workspace_type,
                            workspace.status,
                            workspace.workspace_role,
                            workspace.organization_position,
                            workspace.mutations_allowed,
                            workspace.revision,
                            now
                    ));
                }
                database.workspaceDao().upsertAll(workspaceEntities);
            });
            appPreferences.setLastSyncMillis(now);

            List<CachedWorkspaceEntity> cached = new ArrayList<>();
            for (WorkspaceDto workspace : workspaceDtos) {
                cached.add(new CachedWorkspaceEntity(
                        workspace.id,
                        workspace.name,
                        workspace.workspace_type,
                        workspace.status,
                        workspace.workspace_role,
                        workspace.organization_position,
                        workspace.mutations_allowed,
                        workspace.revision,
                        now
                ));
            }

            String selected = appPreferences.getActiveWorkspaceId();
            boolean stillAvailable = false;
            for (CachedWorkspaceEntity workspace : cached) {
                if (workspace.id.equals(selected)) {
                    stillAvailable = true;
                    break;
                }
            }
            if (!stillAvailable) {
                selected = null;
                for (CachedWorkspaceEntity workspace : cached) {
                    if ("PERSONAL".equalsIgnoreCase(workspace.workspaceType)) {
                        selected = workspace.id;
                        break;
                    }
                }
                appPreferences.setActiveWorkspaceId(selected);
            }
            database.syncOutboxDao().unblockAfterAuthentication(userDto.id, now);
            syncScheduler.schedule(userDto.id);
            return new SessionSnapshot(user, cached, selected);
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        } finally {
            SyncAccountGate.unlockSessionChange();
        }
    }

    public LogoutResult logout() {
        SyncAccountGate.lockSessionChange();
        try {
            boolean serverRevoked = false;
            String refreshToken = tokenVault.getRefreshToken();
            if (!TextUtils.isEmpty(refreshToken)) {
                try {
                    Response<?> response =
                            api.logout(new LogoutRequest(refreshToken)).execute();
                    serverRevoked = response.isSuccessful();
                } catch (Exception ignored) {
                    serverRevoked = false;
                }
            }
            tokenVault.clear();
            appPreferences.clearWorkspaceSelection();
            appPreferences.setLastSyncMillis(0L);
            database.runInTransaction(() -> {
                database.userDao().clear();
                database.workspaceDao().clear();
                database.matterDao().clear();
                database.taskDao().clear();
                database.followUpDao().clear();
            });
            return new LogoutResult(serverRevoked);
        } finally {
            SyncAccountGate.unlockSessionChange();
        }
    }

    public boolean hasLocalSession() {
        return tokenVault.hasSession();
    }

    public void requestRegistrationOtp(String email) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.requestRegistrationOtp(
                            new id.mfahmifauzy.formyjob.data.remote.dto
                                    .RegistrationOtpRequest(email)
                    ).execute();
            if (!response.isSuccessful()) {
                throw mapHttpError(response.code(), response);
            }
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public void verifyRegistrationOtp(String email, String otp) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.verifyRegistrationOtp(
                            new id.mfahmifauzy.formyjob.data.remote.dto
                                    .RegistrationOtpVerifyRequest(email, otp)
                    ).execute();
            if (!response.isSuccessful()) {
                throw mapHttpError(response.code(), response);
            }
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public id.mfahmifauzy.formyjob.data.remote.dto.RegistrationResponse
    registerAccount(
            String email,
            String otp,
            String password,
            String confirmPassword
    ) throws AppError {
        try {
            Response<id.mfahmifauzy.formyjob.data.remote.dto
                    .RegistrationResponse> response =
                    api.registerAccount(
                            new id.mfahmifauzy.formyjob.data.remote.dto
                                    .RegistrationRequest(
                                            email,
                                            otp,
                                            password,
                                            confirmPassword
                                    )
                    ).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpError(response.code(), response);
            }
            return response.body();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public void selectWorkspace(String workspaceId) {
        appPreferences.setActiveWorkspaceId(workspaceId);
    }

    public String getActiveWorkspaceId() {
        return appPreferences.getActiveWorkspaceId();
    }

    private AppError mapHttpError(int code, Response<?> response) {
        if (code == 401) {
            return new AppError(AppError.Kind.UNAUTHORIZED,
                    "Sesi login tidak valid.");
        }
        if (code == 422) {
            return new AppError(AppError.Kind.VALIDATION,
                    "Data tidak valid.");
        }
        if (code >= 500) {
            return new AppError(AppError.Kind.SERVER,
                    "Server FormyJob sedang tidak tersedia.");
        }
        return new AppError(AppError.Kind.UNKNOWN,
                "Permintaan tidak dapat diproses.");
    }
}
