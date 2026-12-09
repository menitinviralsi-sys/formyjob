package id.mfahmifauzy.formyjob.feature.sync;

import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.lifecycle.ViewModelProvider;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;

import java.lang.reflect.Type;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncConflictDto;
import id.mfahmifauzy.formyjob.data.repository.SyncConflictRepository;

public class SyncConflictActivity extends AppCompatActivity {
    private final Gson gson = new Gson();
    private SyncConflictViewModel viewModel;
    private LinearLayout conflictList;
    private View listScroll;
    private View emptyState;
    private View detailScroll;
    private View progress;
    private TextView message;
    private TextView title;
    private TextView reason;
    private TextView localVersion;
    private TextView serverVersion;
    private MaterialButton acceptServer;
    private MaterialButton reapplyLocal;
    private MaterialButton manualResolution;
    private boolean showingDetail;
    private boolean resolutionSucceeded;
    private boolean hasConflicts;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_sync_conflicts);
        SystemBarInsets.apply(this);

        MaterialToolbar toolbar = findViewById(R.id.sync_conflicts_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        conflictList = findViewById(R.id.sync_conflicts_list);
        listScroll = findViewById(R.id.sync_conflicts_list_scroll);
        emptyState = findViewById(R.id.sync_conflicts_empty);
        detailScroll = findViewById(R.id.sync_conflict_detail_scroll);
        progress = findViewById(R.id.sync_conflicts_progress);
        message = findViewById(R.id.sync_conflicts_message);
        title = findViewById(R.id.sync_conflict_title);
        reason = findViewById(R.id.sync_conflict_reason);
        localVersion = findViewById(R.id.sync_conflict_local);
        serverVersion = findViewById(R.id.sync_conflict_server);
        acceptServer = findViewById(R.id.sync_conflict_accept_server);
        reapplyLocal = findViewById(R.id.sync_conflict_reapply_local);
        manualResolution = findViewById(R.id.sync_conflict_manual);

        viewModel = new ViewModelProvider(this).get(SyncConflictViewModel.class);
        viewModel.getConflicts().observe(this, this::renderConflicts);
        viewModel.getSelectedConflict().observe(this, this::renderConflictDetail);
        viewModel.getLoading().observe(this, active -> {
            progress.setVisibility(Boolean.TRUE.equals(active) ? View.VISIBLE : View.GONE);
            setResolutionButtonsEnabled(!Boolean.TRUE.equals(active));
        });
        viewModel.getMessage().observe(this, status -> {
            message.setText(status == null ? "" : status);
            message.setVisibility(status == null || status.isEmpty()
                    ? View.GONE : View.VISIBLE);
        });
        viewModel.getResolved().observe(this, succeeded -> {
            resolutionSucceeded = Boolean.TRUE.equals(succeeded);
            if (resolutionSucceeded) {
                renderConflictDetail(viewModel.getSelectedConflict().getValue());
            }
        });
        viewModel.getSelectedOperation().observe(this, operation -> {
            showingDetail = operation != null;
            updatePanelVisibility();
        });

        acceptServer.setOnClickListener(view -> confirmResolution(
                SyncConflictRepository.ACCEPT_SERVER,
                "Gunakan versi server dan buang perubahan lokal yang konflik?"
        ));
        reapplyLocal.setOnClickListener(view -> confirmResolution(
                SyncConflictRepository.REAPPLY_LOCAL,
                "Kirim ulang perubahan lokal sebagai operasi baru dengan revisi server terbaru?"
        ));
        manualResolution.setOnClickListener(view -> showManualResolution());
        findViewById(R.id.sync_conflict_back).setOnClickListener(view -> {
            showingDetail = false;
            resolutionSucceeded = false;
            viewModel.clearResolvedMessage();
            updatePanelVisibility();
        });

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        container.getDatabase().userDao().observeCurrentUser().observe(this, user -> {
            if (user == null) {
                message.setText("Masuk kembali untuk melihat konflik tersimpan.");
                message.setVisibility(View.VISIBLE);
            } else {
                viewModel.start(user.id);
            }
        });
    }

    private void renderConflicts(List<SyncOutboxEntity> conflicts) {
        conflictList.removeAllViews();
        hasConflicts = conflicts != null && !conflicts.isEmpty();
        if (conflicts == null || conflicts.isEmpty()) {
            updatePanelVisibility();
            return;
        }
        for (SyncOutboxEntity conflict : conflicts) {
            MaterialButton item = new MaterialButton(this);
            item.setText(conflict.entityType + " Â· " + conflict.operationType
                    + "\nRevisi lokal " + conflict.baseRevision
                    + " â†’ server " + conflict.serverRevision);
            item.setAllCaps(false);
            item.setTextAlignment(View.TEXT_ALIGNMENT_VIEW_START);
            item.setOnClickListener(view -> {
                resolutionSucceeded = false;
                viewModel.open(conflict);
            });
            LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
            );
            params.bottomMargin = getResources()
                    .getDimensionPixelSize(R.dimen.spacing_s);
            conflictList.addView(item, params);
        }
        updatePanelVisibility();
    }

    private void renderConflictDetail(SyncConflictDto conflict) {
        if (conflict == null) {
            return;
        }
        title.setText(conflict.entity_type + " Â· " + conflict.operation_type);
        reason.setText("Alasan: " + readableConflictType(conflict.conflict_type)
                + "\nRevisi dasar lokal: " + conflict.base_revision
                + "\nRevisi server saat konflik: " + conflict.server_revision
                + (conflict.resolution_status == null
                ? ""
                : "\nStatus resolusi: " + conflict.resolution_status));
        localVersion.setText("PERUBAHAN LOKAL\n"
                + formatJson(conflict.local_payload));
        Map<String, Object> server = conflict.current_server_snapshot != null
                ? conflict.current_server_snapshot
                : conflict.server_snapshot;
        serverVersion.setText("VERSI SERVER\n" + formatJson(server));

        List<String> actions = conflict.available_actions == null
                ? new ArrayList<>()
                : conflict.available_actions;
        boolean available = !resolutionSucceeded;
        acceptServer.setVisibility(available
                && actions.contains(SyncConflictRepository.ACCEPT_SERVER)
                ? View.VISIBLE : View.GONE);
        reapplyLocal.setVisibility(available
                && actions.contains(SyncConflictRepository.REAPPLY_LOCAL)
                ? View.VISIBLE : View.GONE);
        manualResolution.setVisibility(available
                && actions.contains(SyncConflictRepository.MANUAL)
                ? View.VISIBLE : View.GONE);
    }

    private void confirmResolution(String action, String confirmation) {
        new AlertDialog.Builder(this)
                .setTitle("Konfirmasi penyelesaian")
                .setMessage(confirmation)
                .setNegativeButton("Batal", null)
                .setPositiveButton("Lanjutkan", (dialog, which) ->
                        viewModel.resolve(action, null))
                .show();
    }

    private void showManualResolution() {
        SyncConflictDto conflict = viewModel.getSelectedConflict().getValue();
        if (conflict == null) {
            return;
        }
        EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_TEXT
                | InputType.TYPE_TEXT_FLAG_MULTI_LINE
                | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setMinLines(5);
        input.setGravity(android.view.Gravity.TOP);
        input.setText(gson.toJson(conflict.local_payload));
        new AlertDialog.Builder(this)
                .setTitle("Perubahan manual (JSON)")
                .setMessage("Edit field yang ingin dikirim. Server akan memvalidasi ulang "
                        + "izin, aturan, dan revisi.")
                .setView(input)
                .setNegativeButton("Batal", null)
                .setPositiveButton("Tinjau dan kirim", (dialog, which) -> {
                    Map<String, Object> changes = parseChanges(input.getText().toString());
                    if (changes == null || changes.isEmpty()) {
                        message.setText("Perubahan manual harus berupa objek JSON yang valid.");
                        message.setVisibility(View.VISIBLE);
                        return;
                    }
                    new AlertDialog.Builder(this)
                            .setTitle("Konfirmasi perubahan manual")
                            .setMessage("Kirim perubahan yang dipilih ke server?")
                            .setNegativeButton("Batal", null)
                            .setPositiveButton("Kirim", (confirmDialog, confirmWhich) ->
                                    viewModel.resolve(
                                            SyncConflictRepository.MANUAL,
                                            changes
                                    ))
                            .show();
                })
                .show();
    }

    private Map<String, Object> parseChanges(String json) {
        try {
            Type type = new TypeToken<Map<String, Object>>() { }.getType();
            return gson.fromJson(json, type);
        } catch (RuntimeException exception) {
            return null;
        }
    }

    private String formatJson(Object value) {
        return value == null ? "Data tidak tersedia." : gson.toJson(value);
    }

    private String readableConflictType(String type) {
        if ("CONCURRENT_UPDATE".equals(type)) {
            return "data diperbarui bersamaan";
        }
        if ("DELETE_VS_UPDATE".equals(type)) {
            return "penghapusan berhadapan dengan perubahan";
        }
        if ("UPDATE_VS_DELETE".equals(type)) {
            return "perubahan berhadapan dengan data terhapus";
        }
        return type == null ? "revisi berubah di server" : type;
    }

    private void updatePanelVisibility() {
        listScroll.setVisibility(showingDetail || !hasConflicts ? View.GONE : View.VISIBLE);
        emptyState.setVisibility(showingDetail || hasConflicts ? View.GONE : View.VISIBLE);
        detailScroll.setVisibility(showingDetail ? View.VISIBLE : View.GONE);
    }

    private void setResolutionButtonsEnabled(boolean enabled) {
        acceptServer.setEnabled(enabled);
        reapplyLocal.setEnabled(enabled);
        manualResolution.setEnabled(enabled);
    }
}
