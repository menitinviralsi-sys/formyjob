package id.mfahmifauzy.formyjob.feature.followup;

import android.app.AlertDialog;
import android.content.Intent;
import android.os.Bundle;
import android.text.TextUtils;
import android.view.View;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;

public class FollowUpDetailActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";
    public static final String EXTRA_FOLLOW_UP_ID = "follow_up_id";

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_follow_up_detail);
        SystemBarInsets.apply(this);

        String matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        String followUpId =
                getIntent().getStringExtra(EXTRA_FOLLOW_UP_ID);
        if (TextUtils.isEmpty(matterId)
                || TextUtils.isEmpty(followUpId)) {
            finish();
            return;
        }

        MaterialToolbar toolbar =
                findViewById(R.id.follow_up_detail_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        TextView message =
                findViewById(R.id.follow_up_detail_message);
        TextView note =
                findViewById(R.id.follow_up_detail_note);
        TextView status =
                findViewById(R.id.follow_up_detail_status);
        TextView due =
                findViewById(R.id.follow_up_detail_due);
        TextView previousDue =
                findViewById(R.id.follow_up_detail_previous_due);
        TextView completed =
                findViewById(R.id.follow_up_detail_completed);
        TextView task =
                findViewById(R.id.follow_up_detail_task);
        TextView revision =
                findViewById(R.id.follow_up_detail_revision);
        MaterialButton edit =
                findViewById(R.id.follow_up_detail_edit);
        MaterialButton delete =
                findViewById(R.id.follow_up_detail_delete);
        MaterialButton restore =
                findViewById(R.id.follow_up_detail_restore);

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        String workspaceId =
                container.getAppPreferences().getActiveWorkspaceId();

        Runnable bind = () -> {
            CachedFollowUpEntity followUp =
                    container.getFollowUpRepository()
                            .getCachedDetail(
                                    workspaceId,
                                    matterId,
                                    followUpId
                            );
            if (followUp == null) {
                message.setText(R.string.follow_up_cache_unavailable);
                message.setVisibility(View.VISIBLE);
                return;
            }
            note.setText(followUp.note == null
                    ? "Tidak ada catatan."
                    : followUp.note);
            status.setText("Status: " + followUp.status);
            due.setText("Jatuh tempo: " + followUp.dueAt);
            previousDue.setText(followUp.previousDueAt == null
                    ? "Jadwal sebelumnya: tidak tersedia"
                    : "Jadwal sebelumnya: " + followUp.previousDueAt);
            completed.setText(followUp.completedAt == null
                    ? "Selesai pada: belum"
                    : "Selesai pada: " + followUp.completedAt);
            task.setText(followUp.taskId == null
                    ? getString(R.string.follow_up_task_related_none)
                    : getString(R.string.follow_up_task_label, followUp.taskId));
            revision.setText("Revisi: " + followUp.revision);
            boolean deleted = followUp.deletedAt != null;
            delete.setVisibility(deleted ? View.GONE : View.VISIBLE);
            restore.setVisibility(deleted ? View.VISIBLE : View.GONE);
        };

        bind.run();
        container.getExecutor().execute(() -> {
            try {
                container.getFollowUpRepository()
                        .refreshDetail(workspaceId, matterId, followUpId);
                runOnUiThread(bind);
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    message.setText(FollowUpUiText.formatError(
                            this,
                            exception.getMessage(),
                            R.string.follow_up_load_failed
                    ));
                    message.setVisibility(View.VISIBLE);
                });
            }
        });

        edit.setOnClickListener(view -> {
            CachedFollowUpEntity followUp =
                    container.getFollowUpRepository()
                            .getCachedDetail(
                                    workspaceId,
                                    matterId,
                                    followUpId
                            );
            if (followUp == null) {
                return;
            }
            Intent intent =
                    new Intent(this, FollowUpEditActivity.class);
            intent.putExtra(
                    FollowUpEditActivity.EXTRA_MATTER_ID,
                    matterId
            );
            intent.putExtra(
                    FollowUpEditActivity.EXTRA_FOLLOW_UP_ID,
                    followUpId
            );
            intent.putExtra(
                    FollowUpEditActivity.EXTRA_REVISION,
                    followUp.revision
            );
            startActivity(intent);
        });

        delete.setOnClickListener(view ->
                new AlertDialog.Builder(this)
                        .setTitle(R.string.follow_up_delete_confirm_title)
                        .setMessage(R.string.follow_up_delete_confirm_message)
                        .setNegativeButton("Batal", null)
                        .setPositiveButton("Hapus", (dialog, which) ->
                                container.getExecutor().execute(() -> {
                                    try {
                                        container.getFollowUpRepository()
                                                .deleteFollowUp(
                                                        workspaceId,
                                                        matterId,
                                                        followUpId
                                                );
                                        runOnUiThread(() -> {
                                            bind.run();
                                            finish();
                                        });
                                    } catch (Exception exception) {
                                        runOnUiThread(() -> {
                                            message.setText(FollowUpUiText.formatError(
                                                    this,
                                                    exception.getMessage(),
                                                    R.string.follow_up_delete_failed
                                            ));
                                            message.setVisibility(View.VISIBLE);
                                        });
                                    }
                                }))
                        .show()
        );

        restore.setOnClickListener(view ->
                container.getExecutor().execute(() -> {
                    try {
                        container.getFollowUpRepository()
                                .restoreFollowUp(
                                        workspaceId,
                                        matterId,
                                        followUpId
                                );
                        runOnUiThread(() -> finish());
                    } catch (Exception exception) {
                        runOnUiThread(() -> {
                            message.setText(FollowUpUiText.formatError(
                                    this,
                                    exception.getMessage(),
                                    R.string.follow_up_restore_failed
                            ));
                            message.setVisibility(View.VISIBLE);
                        });
                    }
                })
        );

        edit.setEnabled(true);
        delete.setEnabled(true);
        restore.setEnabled(true);
    }
}
