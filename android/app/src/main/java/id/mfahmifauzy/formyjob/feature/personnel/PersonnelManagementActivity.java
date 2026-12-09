package id.mfahmifauzy.formyjob.feature.personnel;

import android.os.Bundle;
import android.text.TextUtils;
import android.view.View;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.EditText;
import android.widget.ProgressBar;
import android.widget.Spinner;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;
import id.mfahmifauzy.formyjob.data.remote.dto.OrganizationPositionDto;

public class PersonnelManagementActivity extends AppCompatActivity {
    private AppContainer container;
    private Spinner workspace;
    private Spinner invitationType;
    private TextView message;
    private ProgressBar progress;
    private MaterialButton invite;
    private MaterialButton refresh;
    private InvitationAdapter invitationAdapter;
    private final List<AuthorizedWorkspace> authorizedWorkspaces =
            new ArrayList<>();
    private boolean permissionsReady;
    private int selectedWorkspacePosition = -1;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_personnel_management);
        SystemBarInsets.apply(this);

        MaterialToolbar toolbar = findViewById(R.id.personnel_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        EditText email = findViewById(R.id.personnel_email);
        workspace = findViewById(R.id.personnel_workspace);
        invitationType = findViewById(R.id.personnel_invitation_type);
        message = findViewById(R.id.personnel_message);
        progress = findViewById(R.id.personnel_progress);
        invite = findViewById(R.id.personnel_invite);
        refresh = findViewById(R.id.personnel_refresh);
        RecyclerView list = findViewById(R.id.personnel_invitation_list);
        list.setLayoutManager(new LinearLayoutManager(this));

        container = ((TuntasApplication) getApplication()).getAppContainer();
        CachedUserEntity user = container.getDatabase().userDao().getNow();
        if (user == null) {
            showError("Identitas pengguna belum tersedia.");
            setActionsEnabled(false);
            return;
        }
        if (container.getWorkspaceRepository() == null
                || container.getInvitationRepository() == null) {
            showError("Konfigurasi API belum tersedia.");
            setActionsEnabled(false);
            return;
        }

        invitationAdapter = new InvitationAdapter(
                new InvitationAdapter.Actions() {
                    @Override
                    public void resend(InvitationDto invitation) {
                        executeInvitationAction(
                                () -> container.getInvitationRepository()
                                        .resend(invitation.id)
                        );
                    }

                    @Override
                    public void revoke(InvitationDto invitation) {
                        executeInvitationAction(
                                () -> container.getInvitationRepository()
                                        .revoke(invitation.id)
                        );
                    }
                }
        );
        list.setAdapter(invitationAdapter);

        workspace.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(
                    AdapterView<?> parent,
                    View view,
                    int position,
                    long id
            ) {
                if (permissionsReady && position != selectedWorkspacePosition) {
                    updateInvitationTypes();
                }
            }

            @Override
            public void onNothingSelected(AdapterView<?> parent) {
                invitationType.setAdapter(null);
                setActionsEnabled(false);
            }
        });
        invitationType.setOnItemSelectedListener(
                new AdapterView.OnItemSelectedListener() {
                    @Override
                    public void onItemSelected(
                            AdapterView<?> parent,
                            View view,
                            int position,
                            long id
                    ) {
                        if (permissionsReady) {
                            refreshInvitations();
                        }
                    }

                    @Override
                    public void onNothingSelected(AdapterView<?> parent) {
                    }
                }
        );

        invite.setOnClickListener(view -> createInvitation(email));
        refresh.setOnClickListener(view -> refreshInvitations());
        loadAuthorizedWorkspaces();
    }

    private void loadAuthorizedWorkspaces() {
        List<CachedWorkspaceEntity> cachedWorkspaces =
                container.getDatabase().workspaceDao().getAllNow();
        List<CachedWorkspaceEntity> candidates = new ArrayList<>();
        for (CachedWorkspaceEntity cached : cachedWorkspaces) {
            if ("TEAM".equalsIgnoreCase(cached.workspaceType)
                    && "ACTIVE".equals(cached.status)
                    && cached.mutationsAllowed
                    && isOrganizationManager(cached.organizationPosition)) {
                candidates.add(cached);
            }
        }
        if (candidates.isEmpty()) {
            showError("Tidak ada posisi organisasi yang dapat mengelola personel.");
            setActionsEnabled(false);
            return;
        }

        setActionsEnabled(false);
        progress.setVisibility(View.VISIBLE);
        message.setVisibility(View.GONE);
        container.getExecutor().execute(() -> {
            List<AuthorizedWorkspace> resolved = new ArrayList<>();
            try {
                for (CachedWorkspaceEntity cached : candidates) {
                    OrganizationPositionDto permission =
                            container.getWorkspaceRepository()
                                    .getOrganizationPosition(cached.id);
                    if (permission.can_manage_personnel
                            && !permission.getAllowedInvitationTypes().isEmpty()) {
                        resolved.add(new AuthorizedWorkspace(cached, permission));
                    }
                }
                runOnUiThread(() -> applyAuthorizedWorkspaces(resolved));
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    setActionsEnabled(false);
                    showError(exception.getMessage() == null
                            ? "Izin manajemen personel tidak dapat diperiksa."
                            : exception.getMessage());
                });
            }
        });
    }

    private void applyAuthorizedWorkspaces(List<AuthorizedWorkspace> resolved) {
        progress.setVisibility(View.GONE);
        authorizedWorkspaces.clear();
        authorizedWorkspaces.addAll(resolved);
        if (authorizedWorkspaces.isEmpty()) {
            setActionsEnabled(false);
            showError("Server tidak memberikan izin manajemen personel.");
            return;
        }

        List<String> labels = new ArrayList<>();
        for (AuthorizedWorkspace authorized : authorizedWorkspaces) {
            labels.add(authorized.cachedWorkspace.name);
        }
        permissionsReady = true;
        workspace.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                labels
        ));
        workspace.setEnabled(true);
        updateInvitationTypes();
    }

    private void updateInvitationTypes() {
        int selectedPosition = workspace.getSelectedItemPosition();
        if (selectedPosition < 0 || selectedPosition >= authorizedWorkspaces.size()) {
            setActionsEnabled(false);
            return;
        }
        if (selectedPosition == selectedWorkspacePosition) {
            return;
        }

        AuthorizedWorkspace selected = authorizedWorkspaces.get(selectedPosition);
        selectedWorkspacePosition = selectedPosition;
        List<String> allowedTypes = selected.permission.getAllowedInvitationTypes();
        invitationType.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                allowedTypes
        ));
        invitationType.setEnabled(!allowedTypes.isEmpty());
        setActionsEnabled(!allowedTypes.isEmpty());
    }

    private void createInvitation(EditText email) {
        int workspacePosition = workspace.getSelectedItemPosition();
        int typePosition = invitationType.getSelectedItemPosition();
        if (!permissionsReady
                || workspacePosition < 0
                || workspacePosition >= authorizedWorkspaces.size()
                || typePosition < 0) {
            showError("Pilih workspace dan posisi undangan yang diizinkan.");
            return;
        }

        String emailText = email.getText() == null
                ? ""
                : email.getText().toString().trim();
        if (TextUtils.isEmpty(emailText)) {
            showError("Email wajib diisi.");
            return;
        }
        if (container.getNetworkState().getValue() != Boolean.TRUE) {
            showError("Undangan memerlukan koneksi aktif.");
            return;
        }

        AuthorizedWorkspace selected = authorizedWorkspaces.get(workspacePosition);
        String targetPosition = invitationType.getSelectedItem().toString();
        if (!selected.permission.getAllowedInvitationTypes().contains(targetPosition)) {
            showError("Posisi undangan tidak diizinkan oleh server.");
            return;
        }

        invite.setEnabled(false);
        progress.setVisibility(View.VISIBLE);
        message.setVisibility(View.GONE);
        container.getExecutor().execute(() -> {
            try {
                container.getInvitationRepository().create(
                        targetPosition,
                        emailText,
                        Collections.singletonList(selected.cachedWorkspace.id)
                );
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    setActionsEnabled(true);
                    showMessage("Undangan berhasil dikirim.");
                    refreshInvitations();
                });
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    setActionsEnabled(true);
                    showError(exception.getMessage() == null
                            ? "Undangan gagal dibuat."
                            : exception.getMessage());
                });
            }
        });
    }

    private void refreshInvitations() {
        if (!permissionsReady || invitationType.getSelectedItem() == null) {
            return;
        }
        String targetPosition = invitationType.getSelectedItem().toString();
        refresh.setEnabled(false);
        progress.setVisibility(View.VISIBLE);
        container.getExecutor().execute(() -> {
            try {
                List<InvitationDto> invitations =
                        container.getInvitationRepository().list(targetPosition);
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    refresh.setEnabled(true);
                    invitationAdapter.submit(invitations);
                    message.setVisibility(View.GONE);
                });
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    refresh.setEnabled(true);
                    showError(exception.getMessage() == null
                            ? "Undangan tidak dapat dimuat."
                            : exception.getMessage());
                });
            }
        });
    }

    private void executeInvitationAction(InvitationAction action) {
        progress.setVisibility(View.VISIBLE);
        container.getExecutor().execute(() -> {
            try {
                action.run();
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    showMessage("Undangan diperbarui.");
                    refreshInvitations();
                });
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    showError(exception.getMessage() == null
                            ? "Aksi undangan gagal."
                            : exception.getMessage());
                });
            }
        });
    }

    private void setActionsEnabled(boolean enabled) {
        invite.setEnabled(enabled);
        refresh.setEnabled(enabled);
        workspace.setEnabled(enabled);
        invitationType.setEnabled(enabled);
    }

    private void showError(String text) {
        message.setText(text);
        message.setTextColor(getColor(R.color.tuntas_error));
        message.setVisibility(View.VISIBLE);
    }

    private void showMessage(String text) {
        message.setText(text);
        message.setTextColor(getColor(R.color.tuntas_primary));
        message.setVisibility(View.VISIBLE);
    }

    private boolean isOrganizationManager(String position) {
        return "OWNER".equals(position)
                || "MANAGER".equals(position)
                || "SPV".equals(position);
    }

    private interface InvitationAction {
        void run() throws Exception;
    }

    private static class AuthorizedWorkspace {
        private final CachedWorkspaceEntity cachedWorkspace;
        private final OrganizationPositionDto permission;

        private AuthorizedWorkspace(
                CachedWorkspaceEntity cachedWorkspace,
                OrganizationPositionDto permission
        ) {
            this.cachedWorkspace = cachedWorkspace;
            this.permission = permission;
        }
    }
}
