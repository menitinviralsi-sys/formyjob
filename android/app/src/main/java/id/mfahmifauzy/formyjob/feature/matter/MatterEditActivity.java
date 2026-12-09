package id.mfahmifauzy.formyjob.feature.matter;

import android.os.Bundle;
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

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;

public class MatterEditActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";
    public static final String EXTRA_REVISION = "revision";
    private boolean submitting;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_matter_edit);
        SystemBarInsets.apply(this);

        String matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        int revision = getIntent().getIntExtra(EXTRA_REVISION, 1);

        MaterialToolbar toolbar = findViewById(R.id.matter_edit_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        EditText title = findViewById(R.id.matter_edit_title);
        EditText category = findViewById(R.id.matter_edit_category);
        EditText description = findViewById(R.id.matter_edit_description);
        EditText dueAt = findViewById(R.id.matter_edit_due);
        Spinner priority = findViewById(R.id.matter_edit_priority);
        Spinner status = findViewById(R.id.matter_edit_status);
        TextView error = findViewById(R.id.matter_edit_error);
        CircularProgressIndicator progress = findViewById(R.id.matter_edit_progress);
        MaterialButton save = findViewById(R.id.matter_edit_save);

        priority.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                new String[]{"LOW", "MEDIUM", "HIGH", "CRITICAL"}
        ));
        status.setAdapter(new ArrayAdapter<>(
                this,
                android.R.layout.simple_spinner_dropdown_item,
                new String[]{"DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "CANCELLED"}
        ));

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        CachedMatterEntity matter =
                container.getMatterRepository().getCachedDetail(
                        container.getAppPreferences().getActiveWorkspaceId(),
                        matterId
                );
        if (matter != null) {
            title.setText(matter.title);
            category.setText(matter.category);
            description.setText(matter.description);
            dueAt.setText(matter.dueAt);
            setSpinnerValue(priority, matter.priority);
            setSpinnerValue(status, matter.status);
        }

        save.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            if (((TuntasApplication) getApplication())
                    .getAppContainer().getNetworkState().getValue() != Boolean.TRUE) {
                error.setText("Perubahan memerlukan koneksi aktif.");
                error.setVisibility(View.VISIBLE);
                return;
            }
            if (container.getNetworkState().getValue() != Boolean.TRUE) {
                error.setText("Perubahan memerlukan koneksi aktif.");
                error.setVisibility(View.VISIBLE);
                return;
            }
            if (title.getText().toString().trim().isEmpty()
                    || category.getText().toString().trim().isEmpty()) {
                error.setText("Judul dan kategori wajib diisi.");
                error.setVisibility(View.VISIBLE);
                return;
            }
            submitting = true;
            save.setEnabled(false);
            progress.setVisibility(View.VISIBLE);
            container.getExecutor().execute(() -> {
                try {
                    container.getMatterRepository().updateMatter(
                            matterId,
                            revision,
                            category.getText().toString().trim(),
                            priority.getSelectedItem().toString(),
                            status.getSelectedItem().toString(),
                            title.getText().toString().trim(),
                            description.getText().toString().trim(),
                            dueAt.getText().toString().trim().isEmpty()
                                    ? null
                                    : dueAt.getText().toString().trim()
                    );
                    runOnUiThread(() -> {
                        submitting = false;
                        save.setEnabled(true);
                        progress.setVisibility(View.GONE);
                        finish();
                    });
                } catch (Exception exception) {
                    runOnUiThread(() -> {
                        submitting = false;
                        save.setEnabled(true);
                        progress.setVisibility(View.GONE);
                        error.setText(exception.getMessage() == null
                                ? getString(R.string.matter_update_failed)
                                : exception.getMessage());
                        error.setVisibility(View.VISIBLE);
                    });
                }
            });
        });
    }

    private void setSpinnerValue(Spinner spinner, String value) {
        for (int index = 0; index < spinner.getAdapter().getCount(); index++) {
            if (value.equals(spinner.getAdapter().getItem(index).toString())) {
                spinner.setSelection(index);
                return;
            }
        }
    }
}
