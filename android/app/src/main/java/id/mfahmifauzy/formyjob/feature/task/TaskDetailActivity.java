package id.mfahmifauzy.formyjob.feature.task;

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
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;

public class TaskDetailActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";
    public static final String EXTRA_TASK_ID = "task_id";

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_task_detail);
        SystemBarInsets.apply(this);

        String matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        String taskId = getIntent().getStringExtra(EXTRA_TASK_ID);
        if (TextUtils.isEmpty(matterId) || TextUtils.isEmpty(taskId)) {
            finish();
            return;
        }

        MaterialToolbar toolbar = findViewById(R.id.task_detail_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        TextView message = findViewById(R.id.task_detail_message);
        TextView title = findViewById(R.id.task_detail_title);
        TextView status = findViewById(R.id.task_detail_status);
        TextView assignee = findViewById(R.id.task_detail_assignee);
        TextView due = findViewById(R.id.task_detail_due);
        TextView description = findViewById(R.id.task_detail_description);
        TextView revision = findViewById(R.id.task_detail_revision);
        MaterialButton edit = findViewById(R.id.task_detail_edit);
        MaterialButton delete = findViewById(R.id.task_detail_delete);
        MaterialButton restore = findViewById(R.id.task_detail_restore);

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        String workspaceId =
                container.getAppPreferences().getActiveWorkspaceId();

        Runnable bind = () -> {
            CachedTaskEntity task =
                    container.getTaskRepository()
                            .getCachedDetail(workspaceId, matterId, taskId);
            if (task == null) {
                message.setText(R.string.task_cache_unavailable);
                message.setVisibility(View.VISIBLE);
                return;
            }
            title.setText(task.title);
            status.setText("Status: " + task.status);
            assignee.setText(task.assigneeUserId == null
                    ? "Penanggung jawab: tidak ditetapkan"
                    : "Penanggung jawab: " + task.assigneeUserId);
            due.setText(task.dueAt == null
                    ? "Jatuh tempo: tidak tersedia"
                    : "Jatuh tempo: " + task.dueAt);
            description.setText(task.description == null
                    ? "Tidak ada deskripsi."
                    : task.description);
            revision.setText("Revisi: " + task.revision);
            boolean deleted = task.deletedAt != null;
            delete.setVisibility(deleted ? View.GONE : View.VISIBLE);
            restore.setVisibility(deleted ? View.VISIBLE : View.GONE);
        };

        bind.run();
        container.getExecutor().execute(() -> {
            try {
                CachedTaskEntity refreshed =
                        container.getTaskRepository()
                                .refreshDetail(workspaceId, matterId, taskId);
                runOnUiThread(bind);
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    message.setText(exception.getMessage() == null
                            ? getString(R.string.task_load_failed)
                            : exception.getMessage());
                    message.setVisibility(View.VISIBLE);
                });
            }
        });

        edit.setOnClickListener(view -> {
            CachedTaskEntity task =
                    container.getTaskRepository()
                            .getCachedDetail(workspaceId, matterId, taskId);
            if (task == null) {
                return;
            }
            Intent intent = new Intent(this, TaskEditActivity.class);
            intent.putExtra(TaskEditActivity.EXTRA_MATTER_ID, matterId);
            intent.putExtra(TaskEditActivity.EXTRA_TASK_ID, taskId);
            intent.putExtra(TaskEditActivity.EXTRA_REVISION, task.revision);
            startActivity(intent);
        });
        delete.setOnClickListener(view ->
                new AlertDialog.Builder(this)
                        .setTitle(R.string.task_delete_confirm_title)
                        .setMessage(R.string.task_delete_confirm_message)
                        .setNegativeButton("Batal", null)
                        .setPositiveButton("Hapus", (dialog, which) ->
                                container.getExecutor().execute(() -> {
                                    try {
                                        container.getTaskRepository()
                                                .deleteTask(workspaceId, matterId, taskId);
                                        runOnUiThread(() -> {
                                            bind.run();
                                            finish();
                                        });
                                    } catch (Exception exception) {
                                        runOnUiThread(() -> {
                                            message.setText(exception.getMessage());
                                            message.setVisibility(View.VISIBLE);
                                        });
                                    }
                                }))
                        .show()
        );
        restore.setOnClickListener(view ->
                container.getExecutor().execute(() -> {
                    try {
                        container.getTaskRepository()
                                .restoreTask(workspaceId, matterId, taskId);
                        runOnUiThread(() -> {
                            bind.run();
                            finish();
                        });
                    } catch (Exception exception) {
                        runOnUiThread(() -> {
                            message.setText(exception.getMessage());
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
