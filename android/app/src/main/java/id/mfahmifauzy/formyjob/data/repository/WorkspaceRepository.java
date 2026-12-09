package id.mfahmifauzy.formyjob.data.repository;

import androidx.lifecycle.LiveData;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppPreferences;
import id.mfahmifauzy.formyjob.core.network.ApiErrorMapper;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceDetailDto;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceDto;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.OrganizationPositionDto;
import java.util.UUID;
import retrofit2.Response;

public class WorkspaceRepository {
    private final TuntasApi api;
    private final TuntasDatabase database;
    private final AppPreferences preferences;

    public WorkspaceRepository(TuntasApi api, TuntasDatabase database,
                               AppPreferences preferences) {
        this.api = api;
        this.database = database;
        this.preferences = preferences;
    }

    public LiveData<List<CachedWorkspaceEntity>> observeWorkspaces() {
        return database.workspaceDao().observeAll();
    }

    public LiveData<CachedWorkspaceEntity> observeActiveWorkspace() {
        String workspaceId = preferences.getActiveWorkspaceId();
        if (workspaceId == null) {
            return androidx.lifecycle.Transformations.map(
                    database.workspaceDao().observeAll(),
                    workspaces -> workspaces == null || workspaces.isEmpty()
                            ? null
                            : workspaces.get(0)
            );
        }
        return database.workspaceDao().observeById(workspaceId);
    }

    public String createOrganization(String name) throws Exception {
        if (name == null || name.trim().isEmpty()) {
            throw new IllegalArgumentException("Nama organisasi wajib diisi.");
        }
        WorkspaceCreateRequest request =
                new WorkspaceCreateRequest(name.trim(), UUID.randomUUID().toString());
        Response<WorkspaceDetailDto> response =
                api.createOrganization(request).execute();
        if (!response.isSuccessful() || response.body() == null) {
            throw ApiErrorMapper.map(new retrofit2.HttpException(response));
        }
        return response.body().id;
    }

    public OrganizationPositionDto getOrganizationPosition(String workspaceId)
            throws Exception {
        Response<OrganizationPositionDto> response =
                api.organizationPosition(workspaceId).execute();
        if (!response.isSuccessful() || response.body() == null) {
            throw ApiErrorMapper.map(new retrofit2.HttpException(response));
        }
        return response.body();
    }

    public void refresh() throws Exception {
        Response<List<WorkspaceDto>> response = api.workspaces().execute();
        if (!response.isSuccessful() || response.body() == null) {
            throw ApiErrorMapper.map(new retrofit2.HttpException(response));
        }
        long now = System.currentTimeMillis();
        List<CachedWorkspaceEntity> entities =
                new java.util.ArrayList<>();
        for (WorkspaceDto workspace : response.body()) {
            entities.add(new CachedWorkspaceEntity(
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
        database.runInTransaction(() -> {
            database.workspaceDao().clear();
            database.workspaceDao().upsertAll(entities);
        });
        preferences.setLastSyncMillis(now);
        validateActiveWorkspace(entities);
    }

    public CachedWorkspaceEntity refreshDetail(String workspaceId) throws Exception {
        Response<WorkspaceDetailDto> response = api.workspaceDetail(workspaceId).execute();
        if (!response.isSuccessful() || response.body() == null) {
            throw ApiErrorMapper.map(new retrofit2.HttpException(response));
        }
        WorkspaceDetailDto detail = response.body();
        CachedWorkspaceEntity entity = new CachedWorkspaceEntity(
                detail.id,
                detail.name,
                detail.workspace_type,
                detail.status,
                detail.workspace_role,
                detail.organization_position,
                detail.mutations_allowed,
                detail.revision,
                System.currentTimeMillis()
        );
        database.runInTransaction(() ->
                database.workspaceDao().upsertAll(java.util.Collections.singletonList(entity)));
        preferences.setActiveWorkspaceId(detail.id);
        return entity;
    }

    public void selectWorkspace(String workspaceId) {
        preferences.setActiveWorkspaceId(workspaceId);
    }

    public String getActiveWorkspaceId() {
        return preferences.getActiveWorkspaceId();
    }

    private void validateActiveWorkspace(List<CachedWorkspaceEntity> workspaces) {
        String active = preferences.getActiveWorkspaceId();
        if (active == null) {
            for (CachedWorkspaceEntity workspace : workspaces) {
                if ("PERSONAL".equalsIgnoreCase(workspace.workspaceType)) {
                    preferences.setActiveWorkspaceId(workspace.id);
                    return;
                }
            }
            return;
        }
        for (CachedWorkspaceEntity workspace : workspaces) {
            if (workspace.id.equals(active)) {
                return;
            }
        }
        preferences.clearWorkspaceSelection();
    }
}
