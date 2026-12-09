package id.mfahmifauzy.formyjob.feature.followup;

import android.os.Bundle;
import android.text.TextUtils;
import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.EditText;
import android.widget.Spinner;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.progressindicator.CircularProgressIndicator;

import java.util.ArrayList;
import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;

public class FollowUpEditActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";
    public static final String EXTRA_FOLLOW_UP_ID = "follow_up_id";
    public static final String EXTRA_REVISION = "revision";
    private boolean submitting;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_follow_up_edit);
        SystemBarInsets.apply(this);

        String matterId =
                getIntent().getStringExtra(EXTRA_MATTER_ID);
        String followUpId =
                getIntent().getStringExtra(EXTRA_FOLLOW_UP_ID);
        int revision =
                getIntent().getIntExtra(EXTRA_REVISION, 1);

        MaterialToolbar toolbar =
                findViewById(R.id.follow_up_edit_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        EditText note =
                findViewById(R.id.follow_up_edit_note);
        EditText dueAt =
                findViewById(R.id.follow_up_edit_due);
        Spinner task =
                findViewById(R.id.follow_up_edit_task);
        Spinner status =
                findViewById(R.id.follow_up_edit_status);
        TextView error =
                findViewById(R.id.follow_up_edit_error);
        CircularProgressIndicator progress =
                findViewById(R.id.follow_up_edit_progress);
        MaterialButton save =
                findViewById(R.id.follow_up_edit_save);

        status.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                new String[]{
                        "PENDING",
                        "COMPLETED",
                        "POSTPONED",
                        "CANCELLED"
                }
        ));

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        String workspaceId =
                container.getAppPreferences().getActiveWorkspaceId();
        CachedFollowUpEntity followUp =
                container.getFollowUpRepository()
                        .getCachedDetail(
                                workspaceId,
                                matterId,
                                followUpId
                        );
        if (followUp == null) {
            error.setText(R.string.follow_up_reload_before_edit);
            error.setVisibility(View.VISIBLE);
            return;
        }

        note.setText(followUp.note);
        dueAt.setText(followUp.dueAt);
        setSpinner(status, followUp.status);

        List<CachedTaskEntity> tasks =
                container.getTaskRepository()
                        .getCachedList(workspaceId, matterId);
        List<String> taskLabels = new ArrayList<>();
        taskLabels.add(getString(R.string.follow_up_task_none));
        for (CachedTaskEntity cachedTask : tasks) {
            taskLabels.add(cachedTask.id);
        }
        task.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                taskLabels
        ));
        if (followUp.taskId == null) {
            task.setSelection(0);
        } else {
            for (int index = 0; index < taskLabels.size(); index++) {
                if (followUp.taskId.equals(taskLabels.get(index))) {
                    task.setSelection(index);
                    break;
                }
            }
        }

        save.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            if (container.getNetworkState().getValue()
                    != Boolean.TRUE) {
                error.setText(
                        "Perubahan memerlukan koneksi aktif."
                );
                error.setVisibility(View.VISIBLE);
                return;
            }
            String dueText =
                    dueAt.getText().toString().trim();
            if (TextUtils.isEmpty(dueText)) {
                error.setText(R.string.follow_up_due_required);
                error.setVisibility(View.VISIBLE);
                return;
            }
            if (!dueText.matches(
                    "^.*(Z|[+-][0-9]{2}:?[0-9]{2})$"
            )) {
                error.setText(R.string.follow_up_date_timezone_required);
                error.setVisibility(View.VISIBLE);
                return;
            }

            String selectedTaskId =
                    task.getSelectedItemPosition() == 0
                            ? null
                            : task.getSelectedItem().toString();
            submitting = true;
            save.setEnabled(false);
            progress.setVisibility(View.VISIBLE);
            error.setVisibility(View.GONE);

            container.getExecutor().execute(() -> {
                try {
                    container.getFollowUpRepository()
                            .updateFollowUp(
                                    workspaceId,
                                    matterId,
                                    followUpId,
                                    revision,
                                    selectedTaskId,
                                    note.getText().toString().trim(),
                                    status.getSelectedItem().toString(),
                                    dueText
                            );
                    runOnUiThread(this::finish);
                } catch (Exception exception) {
                    runOnUiThread(() -> {
                        submitting = false;
                        save.setEnabled(true);
                        progress.setVisibility(View.GONE);
                        error.setText(FollowUpUiText.formatError(
                                this,
                                exception.getMessage(),
                                R.string.follow_up_update_failed
                        ));
                        error.setVisibility(View.VISIBLE);
                    });
                }
            });
        });
    }

    private void setSpinner(
            Spinner spinner,
            String value
    ) {
        for (int index = 0;
             index < spinner.getAdapter().getCount();
             index++) {
            if (value.equals(
                    spinner.getAdapter()
                            .getItem(index)
                            .toString()
            )) {
                spinner.setSelection(index);
                return;
            }
        }
    }
}
