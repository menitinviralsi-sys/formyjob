package id.mfahmifauzy.formyjob.feature.dashboard;

import android.os.Bundle;
import android.util.Log;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.Transformations;

import com.google.android.material.button.MaterialButton;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;
import java.util.Locale;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.feature.sync.SyncConflictActivity;

public class DashboardFragment extends Fragment {
    private static final String TAG = "DashboardFragment";

    private DashboardViewModel viewModel;
    private String currentUserId;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater,
                             @Nullable ViewGroup container,
                             @Nullable Bundle savedInstanceState) {
        return inflater.inflate(R.layout.fragment_dashboard, container, false);
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        AppContainer appContainer =
                ((TuntasApplication) requireActivity().getApplication()).getAppContainer();
        viewModel = new DashboardViewModel(appContainer);

        TextView greeting = view.findViewById(R.id.dashboard_greeting);
        TextView identity = view.findViewById(R.id.dashboard_identity);
        TextView workspace = view.findViewById(R.id.dashboard_workspace);
        TextView role = view.findViewById(R.id.dashboard_role);
        TextView sync = view.findViewById(R.id.dashboard_sync);
        TextView outboxStatus = view.findViewById(R.id.dashboard_outbox_status);
        TextView connectivity = view.findViewById(R.id.dashboard_connectivity);
        MaterialButton retrySync = view.findViewById(R.id.dashboard_retry_sync);
        MaterialButton reviewConflicts =
                view.findViewById(R.id.dashboard_review_conflicts);

        viewModel.getCurrentUser().observe(getViewLifecycleOwner(), user -> {
            currentUserId = user == null ? null : user.id;
            if (user == null) {
                greeting.setText("Selamat datang");
                identity.setText("Belum ada identitas tersinkron");
            } else {
                greeting.setText("Halo, " + user.email);
                identity.setText(user.email + " â€¢ " + user.globalRole);
            }
        });
        Transformations.switchMap(viewModel.getCurrentUser(), user -> user == null
                ? new MutableLiveData<List<SyncOutboxEntity>>()
                : appContainer.getSyncRepository().observeOutstanding(user.id))
                .observe(getViewLifecycleOwner(), operations -> {
                    outboxStatus.setText(formatOutboxStatus(operations));
                    retrySync.setVisibility(hasFailedOperations(operations)
                            ? View.VISIBLE : View.GONE);
                    reviewConflicts.setVisibility(hasConflicts(operations)
                            ? View.VISIBLE : View.GONE);
                });
        reviewConflicts.setOnClickListener(button ->
                startActivity(new android.content.Intent(
                        requireContext(),
                        SyncConflictActivity.class
                )));
        retrySync.setOnClickListener(button -> {
            String retryUserId = currentUserId;
            if (retryUserId == null) {
                return;
            }
            android.app.Activity activity = requireActivity();
            retrySync.setEnabled(false);
            appContainer.getExecutor().execute(() -> {
                try {
                    int retried = appContainer.getSyncRepository()
                            .retryFailedOperations(retryUserId);
                    activity.runOnUiThread(() -> {
                        if (!isAdded()) {
                            return;
                        }
                        retrySync.setEnabled(true);
                        outboxStatus.setText(retried == 0
                                ? "Tidak ada operasi gagal untuk dicoba ulang."
                                : retried + " operasi dijadwalkan untuk dicoba ulang.");
                    });
                } catch (RuntimeException exception) {
                    Log.e(TAG, "Failed to retry queued operations", exception);
                    activity.runOnUiThread(() -> {
                        if (!isAdded()) {
                            return;
                        }
                        retrySync.setEnabled(true);
                        outboxStatus.setText(
                                "Operasi gagal tidak dapat dijadwalkan untuk dicoba ulang."
                        );
                    });
                }
            });
        });
        viewModel.getActiveWorkspace().observe(getViewLifecycleOwner(), ws -> {
            if (ws == null) {
                workspace.setText("Belum ada workspace aktif");
                role.setText("Peran belum tersedia");
            } else {
                workspace.setText(ws.name);
                role.setText("Jenis: " + ("PERSONAL".equals(ws.workspaceType)
                        ? "Personal" : "Tim")
                        + (ws.workspaceRole == null
                        ? "" : " â€¢ Peran " + ws.workspaceRole));
            }
        });
        viewModel.getOnline().observe(getViewLifecycleOwner(), online -> {
            connectivity.setText(Boolean.TRUE.equals(online)
                    ? "Status: Terhubung"
                    : "Status: Offline");
        });
        long lastSync = appContainer.getAppPreferences().getLastSyncMillis();
        if (lastSync <= 0) {
            sync.setText("Sinkronisasi terakhir: belum tersedia");
        } else {
            SimpleDateFormat formatter =
                    new SimpleDateFormat("dd MMM yyyy, HH:mm", new Locale("id", "ID"));
            sync.setText("Sinkronisasi terakhir: " + formatter.format(new Date(lastSync)));
        }
    }

    private String formatOutboxStatus(List<SyncOutboxEntity> operations) {
        if (operations == null) {
            return "Status perubahan offline belum tersedia.";
        }
        int pending = 0;
        int processing = 0;
        int retry = 0;
        int blockedAuth = 0;
        int conflicts = 0;
        int failed = 0;
        SyncOutboxEntity firstConflict = null;
        for (SyncOutboxEntity operation : operations) {
            switch (operation.syncStatus) {
                case "PENDING":
                    pending++;
                    break;
                case "PROCESSING":
                    processing++;
                    break;
                case "RETRY":
                    retry++;
                    break;
                case "BLOCKED_AUTH":
                    blockedAuth++;
                    break;
                case "CONFLICT":
                    conflicts++;
                    if (firstConflict == null) {
                        firstConflict = operation;
                    }
                    break;
                case "FAILED":
                    failed++;
                    break;
                default:
                    break;
            }
        }
        if (pending + processing + retry + blockedAuth + conflicts + failed == 0) {
            return "Semua perubahan lokal sudah tersinkron.";
        }
        return "Perubahan offline â€” menunggu: " + pending
                + ", dikirim: " + processing
                + ", coba lagi: " + retry
                + ", perlu masuk ulang: " + blockedAuth
                + ", konflik: " + conflicts
                + ", gagal: " + failed
                + (conflicts > 0
                ? ". " + describeConflict(firstConflict)
                : "");
    }

    private String describeConflict(SyncOutboxEntity conflict) {
        if (conflict == null) {
            return "Konflik tidak digabung otomatis dan memerlukan peninjauan.";
        }
        return "Konflik " + conflict.entityType
                + ": revisi lokal " + conflict.baseRevision
                + ", revisi server " + conflict.serverRevision
                + ". Data lokal disimpan; tidak ada auto-merge.";
    }

    private boolean hasFailedOperations(List<SyncOutboxEntity> operations) {
        if (operations == null) {
            return false;
        }
        for (SyncOutboxEntity operation : operations) {
            if ("FAILED".equals(operation.syncStatus)) {
                return true;
            }
        }
        return false;
    }

    private boolean hasConflicts(List<SyncOutboxEntity> operations) {
        if (operations == null) {
            return false;
        }
        for (SyncOutboxEntity operation : operations) {
            if ("CONFLICT".equals(operation.syncStatus)
                    && !"RESOLVED".equals(operation.resolutionStatus)) {
                return true;
            }
        }
        return false;
    }
}
