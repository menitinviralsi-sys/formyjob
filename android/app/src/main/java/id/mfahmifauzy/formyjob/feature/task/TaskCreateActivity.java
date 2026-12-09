package id.mfahmifauzy.formyjob.feature.task;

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
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.remote.dto.MembershipDto;

public class TaskCreateActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";
    private boolean submitting;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_task_create);
        SystemBarInsets.apply(this);

        String matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        if (TextUtils.isEmpty(matterId)) {
            finish();
            return;
        }

        MaterialToolbar toolbar = findViewById(R.id.task_create_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        EditText title = findViewById(R.id.task_create_title);
        EditText description = findViewById(R.id.task_create_description);
        EditText dueAt = findViewById(R.id.task_create_due);
        EditText sequence = findViewById(R.id.task_create_sequence);
        Spinner status = findViewById(R.id.task_create_status);
        Spinner assignee = findViewById(R.id.task_create_assignee);
        TextView error = findViewById(R.id.task_create_error);
        CircularProgressIndicator progress = findViewById(R.id.task_create_progress);
        MaterialButton save = findViewById(R.id.task_create_save);

        status.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                new String[]{"OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"}
        ));

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        String workspaceId =
                container.getAppPreferences().getActiveWorkspaceId();
        CachedWorkspaceEntity workspace =
                container.getDatabase().workspaceDao().getByIdNow(workspaceId);
        CachedMatterEntity matter =
                container.getMatterRepository().getCachedDetail(workspaceId, matterId);
        CachedUserEntity currentUser =
                container.getDatabase().userDao().getNow();

        List<String> assigneeLabels = new ArrayList<>();
        assigneeLabels.add("Tidak ditetapkan");
        if (workspace != null
                && "PERSONAL".equalsIgnoreCase(workspace.workspaceType)
                && currentUser != null) {
            assigneeLabels.add(currentUser.id);
        }
        assignee.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                assigneeLabels
        ));

        if (workspace != null
                && "TEAM".equalsIgnoreCase(workspace.workspaceType)) {
            container.getExecutor().execute(() -> {
                try {
                    List<MembershipDto> members =
                            container.getTaskRepository()
                                    .getActiveWorkspaceMembers(workspaceId);
                    List<String> teamLabels = new ArrayList<>();
                    teamLabels.add("Tidak ditetapkan");
                    for (MembershipDto member : members) {
                        teamLabels.add(member.user_id);
                    }
                    runOnUiThread(() -> assignee.setAdapter(new ArrayAdapter<>(
                            this,
                            android.R.layout.simple_spinner_dropdown_item,
                            teamLabels
                    )));
                } catch (Exception ignored) {
                }
            });
        }

        save.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            if (container.getNetworkState().getValue() != Boolean.TRUE) {
                error.setText("Perubahan memerlukan koneksi aktif.");
                error.setVisibility(View.VISIBLE);
                return;
            }
            String titleText = title.getText().toString().trim();
            if (TextUtils.isEmpty(titleText)) {
                error.setText(R.string.task_title_required);
                error.setVisibility(View.VISIBLE);
                return;
            }
            String dueText = dueAt.getText().toString().trim();
            if (!TextUtils.isEmpty(dueText)
                    && !dueText.matches("^.*(Z|[+-][0-9]{2}:?[0-9]{2})$")) {
                error.setText(R.string.task_date_timezone_required);
                error.setVisibility(View.VISIBLE);
                return;
            }
            Integer sequenceNumber = null;
            if (!TextUtils.isEmpty(sequence.getText().toString().trim())) {
                try {
                    sequenceNumber = Integer.parseInt(
                            sequence.getText().toString().trim()
                    );
                    if (sequenceNumber < 0) {
                        throw new NumberFormatException();
                    }
                } catch (Exception exception) {
                    error.setText("Urutan harus berupa angka non-negatif.");
                    error.setVisibility(View.VISIBLE);
                    return;
                }
            }
            if (matter == null
                    || currentUser == null
                    || !matter.ownerUserId.equals(currentUser.id)) {
                error.setText(R.string.task_owner_create_denied);
                error.setVisibility(View.VISIBLE);
                return;
            }

            String selectedAssignee = assignee.getSelectedItemPosition() == 0
                    ? null
                    : assignee.getSelectedItem().toString();
            String selectedStatus = status.getSelectedItem().toString();
            Integer finalSequenceNumber = sequenceNumber;
            submitting = true;
            save.setEnabled(false);
            progress.setVisibility(View.VISIBLE);
            error.setVisibility(View.GONE);

            container.getExecutor().execute(() -> {
                try {
                    container.getTaskRepository().createTask(
                            workspaceId,
                            matterId,
                            titleText,
                            description.getText().toString().trim(),
                            selectedAssignee,
                            selectedStatus,
                            finalSequenceNumber,
                            TextUtils.isEmpty(dueText) ? null : dueText
                    );
                    runOnUiThread(() -> finish());
                } catch (Exception exception) {
                    runOnUiThread(() -> {
                        submitting = false;
                        save.setEnabled(true);
                        progress.setVisibility(View.GONE);
                        error.setText(exception.getMessage() == null
                                ? getString(R.string.task_create_failed)
                                : exception.getMessage());
                        error.setVisibility(View.VISIBLE);
                    });
                }
            });
        });
    }
}
