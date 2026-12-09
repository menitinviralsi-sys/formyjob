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
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;

public class FollowUpCreateActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";
    private boolean submitting;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_follow_up_create);
        SystemBarInsets.apply(this);

        String matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        if (TextUtils.isEmpty(matterId)) {
            finish();
            return;
        }

        MaterialToolbar toolbar = findViewById(R.id.follow_up_create_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        EditText note = findViewById(R.id.follow_up_create_note);
        EditText dueAt = findViewById(R.id.follow_up_create_due);
        Spinner task = findViewById(R.id.follow_up_create_task);
        Spinner status = findViewById(R.id.follow_up_create_status);
        TextView error = findViewById(R.id.follow_up_create_error);
        CircularProgressIndicator progress =
                findViewById(R.id.follow_up_create_progress);
        MaterialButton save = findViewById(R.id.follow_up_create_save);

        status.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                new String[]{"PENDING", "COMPLETED", "POSTPONED", "CANCELLED"}
        ));

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        String workspaceId =
                container.getAppPreferences().getActiveWorkspaceId();
        CachedMatterEntity matter =
                container.getMatterRepository()
                        .getCachedDetail(workspaceId, matterId);
        CachedUserEntity currentUser =
                container.getDatabase().userDao().getNow();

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

        save.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            if (container.getNetworkState().getValue() != Boolean.TRUE) {
                error.setText("Perubahan memerlukan koneksi aktif.");
                error.setVisibility(View.VISIBLE);
                return;
            }
            String dueText = dueAt.getText().toString().trim();
            if (TextUtils.isEmpty(dueText)) {
                error.setText(R.string.follow_up_due_required);
                error.setVisibility(View.VISIBLE);
                return;
            }
            if (!dueText.matches("^.*(Z|[+-][0-9]{2}:?[0-9]{2})$")) {
                error.setText(R.string.follow_up_date_timezone_required);
                error.setVisibility(View.VISIBLE);
                return;
            }
            if (matter == null
                    || currentUser == null
                    || !matter.ownerUserId.equals(currentUser.id)) {
                error.setText(R.string.matter_owner_follow_up_create_denied);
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
                    container.getFollowUpRepository().createFollowUp(
                            workspaceId,
                            matterId,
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
                                R.string.follow_up_create_failed
                        ));
                        error.setVisibility(View.VISIBLE);
                    });
                }
            });
        });
    }
}
