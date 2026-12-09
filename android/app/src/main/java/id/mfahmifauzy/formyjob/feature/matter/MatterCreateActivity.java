package id.mfahmifauzy.formyjob.feature.matter;

import android.os.Bundle;
import android.content.Intent;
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

import java.util.UUID;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;

public class MatterCreateActivity extends AppCompatActivity {
    private boolean submitting;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_matter_create);
        SystemBarInsets.apply(this);

        MaterialToolbar toolbar = findViewById(R.id.matter_create_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());

        EditText title = findViewById(R.id.matter_create_title);
        EditText category = findViewById(R.id.matter_create_category);
        EditText description = findViewById(R.id.matter_create_description);
        EditText owner = findViewById(R.id.matter_create_owner);
        EditText dueAt = findViewById(R.id.matter_create_due);
        Spinner priority = findViewById(R.id.matter_create_priority);
        Spinner status = findViewById(R.id.matter_create_status);
        TextView error = findViewById(R.id.matter_create_error);
        CircularProgressIndicator progress = findViewById(R.id.matter_create_progress);
        MaterialButton save = findViewById(R.id.matter_create_save);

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

        TuntasApplication application = (TuntasApplication) getApplication();
        AppContainer container = application.getAppContainer();
        CachedWorkspaceEntity activeWorkspace =
                container.getDatabase().workspaceDao()
                        .getByIdNow(container.getAppPreferences().getActiveWorkspaceId());
        CachedUserEntity currentUser = container.getDatabase().userDao().getNow();
        if (currentUser != null && activeWorkspace != null) {
            owner.setText(currentUser.id);
            if ("PERSONAL".equalsIgnoreCase(activeWorkspace.workspaceType)) {
                owner.setEnabled(false);
            }
        }

        save.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            String titleText = title.getText().toString().trim();
            String categoryText = category.getText().toString().trim();
            String ownerText = owner.getText().toString().trim();
            if (titleText.isEmpty()) {
                error.setText(R.string.matter_title_required);
                error.setVisibility(View.VISIBLE);
                return;
            }
            if (categoryText.isEmpty()) {
                error.setText("Kategori wajib diisi.");
                error.setVisibility(View.VISIBLE);
                return;
            }

            CachedWorkspaceEntity active =
                    container.getDatabase().workspaceDao()
                            .getByIdNow(container.getAppPreferences().getActiveWorkspaceId());
            CachedUserEntity current =
                    container.getDatabase().userDao().getNow();
            if (active == null) {
                error.setText("Workspace aktif belum tersedia.");
                error.setVisibility(View.VISIBLE);
                return;
            }
            String ownerId = ownerText;
            if ("PERSONAL".equalsIgnoreCase(active.workspaceType)) {
                if (current == null) {
                    error.setText("Identitas pengguna belum tersedia.");
                    error.setVisibility(View.VISIBLE);
                    return;
                }
                ownerId = current.id;
                owner.setText(ownerId);
            } else if (ownerId.isEmpty()) {
                if (current != null) {
                    ownerId = current.id;
                    owner.setText(ownerId);
                } else {
                    error.setText(R.string.matter_owner_uuid_required);
                    error.setVisibility(View.VISIBLE);
                    return;
                }
            }

            String dueText = dueAt.getText().toString().trim();
            if (!dueText.isEmpty() && !dueText.matches("^.*(Z|[+-][0-9]{2}:?[0-9]{2})$")) {
                error.setText("Tanggal harus menyertakan zona waktu.");
                error.setVisibility(View.VISIBLE);
                return;
            }

            try {
                UUID.fromString(ownerId);
            } catch (Exception exception) {
                error.setText("UUID pemilik tidak valid.");
                error.setVisibility(View.VISIBLE);
                return;
            }

            submitting = true;
            save.setEnabled(false);
            progress.setVisibility(View.VISIBLE);
            error.setVisibility(View.GONE);

            String finalOwnerId = ownerId;
            container.getExecutor().execute(() -> {
                try {
                    CachedMatterEntity created =
                            container.getMatterRepository().createMatter(
                                    active.id,
                                    finalOwnerId,
                                    categoryText,
                                    priority.getSelectedItem().toString(),
                                    status.getSelectedItem().toString(),
                                    titleText,
                                    description.getText().toString().trim(),
                                    dueText.isEmpty() ? null : dueText
                            );
                    runOnUiThread(() -> {
                        submitting = false;
                        save.setEnabled(true);
                        progress.setVisibility(View.GONE);
                        Intent intent = new Intent(this, MatterDetailActivity.class);
                        intent.putExtra(MatterDetailActivity.EXTRA_MATTER_ID, created.id);
                        startActivity(intent);
                        finish();
                    });
                } catch (Exception exception) {
                    runOnUiThread(() -> {
                        submitting = false;
                        save.setEnabled(true);
                        progress.setVisibility(View.GONE);
                        error.setText(exception.getMessage() == null
                                ? getString(R.string.matter_create_failed)
                                : exception.getMessage());
                        error.setVisibility(View.VISIBLE);
                    });
                }
            });
        });
    }
}
