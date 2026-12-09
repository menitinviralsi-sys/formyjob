package id.mfahmifauzy.formyjob.feature.matter;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.progressindicator.CircularProgressIndicator;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.feature.task.TaskAdapter;
import id.mfahmifauzy.formyjob.feature.task.TaskCreateActivity;
import id.mfahmifauzy.formyjob.feature.task.TaskDetailActivity;
import id.mfahmifauzy.formyjob.feature.task.TaskListViewModel;
import id.mfahmifauzy.formyjob.feature.followup.FollowUpAdapter;
import id.mfahmifauzy.formyjob.feature.followup.FollowUpCreateActivity;
import id.mfahmifauzy.formyjob.feature.followup.FollowUpDetailActivity;
import id.mfahmifauzy.formyjob.feature.followup.FollowUpListViewModel;

public class MatterDetailActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";

    private MatterDetailViewModel viewModel;
    private TaskListViewModel taskViewModel;
    private FollowUpListViewModel followUpViewModel;
    private String matterId;
    private boolean matterOwner;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_matter_detail);
        SystemBarInsets.apply(this);

        matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        if (matterId == null) {
            finish();
            return;
        }

        MaterialToolbar toolbar = findViewById(R.id.matter_detail_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        TextView message = findViewById(R.id.matter_detail_message);
        CircularProgressIndicator loading = findViewById(R.id.matter_detail_progress_indicator);
        MaterialButton edit = findViewById(R.id.matter_detail_edit);
        MaterialButton delete = findViewById(R.id.matter_detail_delete);
        MaterialButton restore = findViewById(R.id.matter_detail_restore);
        MaterialButton timeline = findViewById(R.id.matter_detail_timeline);
        MaterialButton taskCreate = findViewById(R.id.matter_detail_task_create);
        MaterialButton taskRefresh = findViewById(R.id.matter_detail_task_refresh);
        MaterialButton followUpCreate = findViewById(R.id.matter_detail_follow_up_create);
        MaterialButton followUpRefresh = findViewById(R.id.matter_detail_follow_up_refresh);
        RecyclerView taskList = findViewById(R.id.matter_detail_task_list);
        RecyclerView followUpList = findViewById(R.id.matter_detail_follow_up_list);
        TextView taskEmpty = findViewById(R.id.matter_detail_task_empty);
        TextView followUpEmpty = findViewById(R.id.matter_detail_follow_up_empty);

        taskList.setLayoutManager(new LinearLayoutManager(this));
        followUpList.setLayoutManager(new LinearLayoutManager(this));
        TaskAdapter taskAdapter = new TaskAdapter(task -> {
            Intent intent = new Intent(this, TaskDetailActivity.class);
            intent.putExtra(TaskDetailActivity.EXTRA_MATTER_ID, matterId);
            intent.putExtra(TaskDetailActivity.EXTRA_TASK_ID, task.id);
            startActivity(intent);
        });
        FollowUpAdapter followUpAdapter = new FollowUpAdapter(followUp -> {
            Intent intent = new Intent(this, FollowUpDetailActivity.class);
            intent.putExtra(FollowUpDetailActivity.EXTRA_MATTER_ID, matterId);
            intent.putExtra(FollowUpDetailActivity.EXTRA_FOLLOW_UP_ID, followUp.id);
            startActivity(intent);
        });
        taskList.setAdapter(taskAdapter);
        followUpList.setAdapter(followUpAdapter);

        AppContainer container = ((TuntasApplication) getApplication()).getAppContainer();
        viewModel = new MatterDetailViewModel(container);
        taskViewModel = new TaskListViewModel(container);
        followUpViewModel = new FollowUpListViewModel(
                container,
                getString(R.string.follow_up_label),
                getString(R.string.follow_up_load_failed)
        );
        String workspaceId = container.getAppPreferences().getActiveWorkspaceId();

        viewModel.getDetailState().observe(this, state -> {
            loading.setVisibility(
                    state.status == Resource.Status.LOADING
                            ? View.VISIBLE
                            : View.GONE
            );
            if (state.status == Resource.Status.ERROR) {
                message.setText(state.message);
                message.setVisibility(View.VISIBLE);
            } else if (state.status == Resource.Status.SUCCESS && state.data != null) {
                message.setVisibility(View.GONE);
                bindMatter(state.data);
            }
        });

        viewModel.getOnline().observe(this, online -> {
            boolean isOnline = Boolean.TRUE.equals(online);
            edit.setEnabled(matterOwner);
            delete.setEnabled(matterOwner);
            restore.setEnabled(matterOwner);
            taskRefresh.setEnabled(isOnline);
            followUpRefresh.setEnabled(isOnline);
            taskCreate.setEnabled(matterOwner);
            followUpCreate.setEnabled(matterOwner);
            if (!isOnline) {
                message.setText(R.string.matter_detail_offline);
                message.setVisibility(View.VISIBLE);
            }
        });

        edit.setOnClickListener(view -> {
            CachedMatterEntity matter =
                    container.getMatterRepository()
                            .getCachedDetail(
                                    container.getAppPreferences().getActiveWorkspaceId(),
                                    matterId
                            );
            if (matter == null) {
                message.setText("Muat ulang detail sebelum mengubah.");
                message.setVisibility(View.VISIBLE);
                return;
            }
            String currentUserId = container.getDatabase().userDao().getNow().id;
            if (!matter.ownerUserId.equals(currentUserId)) {
                message.setText(R.string.matter_owner_edit_denied);
                message.setVisibility(View.VISIBLE);
                return;
            }
            Intent intent = new Intent(this, MatterEditActivity.class);
            intent.putExtra(MatterEditActivity.EXTRA_MATTER_ID, matter.id);
            intent.putExtra(MatterEditActivity.EXTRA_REVISION, matter.revision);
            startActivity(intent);
        });

        delete.setOnClickListener(view ->
                new AlertDialog.Builder(this)
                        .setTitle(R.string.matter_delete_confirm_title)
                        .setMessage(R.string.matter_delete_confirm_message)
                        .setNegativeButton("Batal", null)
                        .setPositiveButton("Hapus", (dialog, which) ->
                                viewModel.deleteMatter())
                        .show()
        );

        restore.setOnClickListener(view -> viewModel.restoreMatter());

        timeline.setOnClickListener(view -> {
            Intent intent = new Intent(this, MatterTimelineActivity.class);
            intent.putExtra(MatterTimelineActivity.EXTRA_MATTER_ID, matterId);
            startActivity(intent);
        });

        taskCreate.setOnClickListener(view -> {
            if (!matterOwner) {
                message.setText(R.string.matter_owner_task_create_denied);
                message.setVisibility(View.VISIBLE);
                return;
            }
            Intent intent = new Intent(this, TaskCreateActivity.class);
            intent.putExtra(TaskCreateActivity.EXTRA_MATTER_ID, matterId);
            startActivity(intent);
        });
        followUpCreate.setOnClickListener(view -> {
            if (!matterOwner) {
                message.setText(R.string.matter_owner_follow_up_create_denied);
                message.setVisibility(View.VISIBLE);
                return;
            }
            Intent intent = new Intent(this, FollowUpCreateActivity.class);
            intent.putExtra(FollowUpCreateActivity.EXTRA_MATTER_ID, matterId);
            startActivity(intent);
        });
        taskRefresh.setOnClickListener(view -> taskViewModel.refresh());
        followUpRefresh.setOnClickListener(view -> followUpViewModel.refresh());

        taskViewModel.observe(workspaceId, matterId).observe(this, tasks -> {
            taskAdapter.submit(tasks);
            taskEmpty.setVisibility(tasks == null || tasks.isEmpty()
                    ? View.VISIBLE
                    : View.GONE);
        });
        followUpViewModel.observe(workspaceId, matterId).observe(this, followUps -> {
            followUpAdapter.submit(followUps);
            followUpEmpty.setVisibility(followUps == null || followUps.isEmpty()
                    ? View.VISIBLE
                    : View.GONE);
        });
        taskViewModel.refresh();
        followUpViewModel.refresh();

        viewModel.load(matterId);
    }


    private void bindMatter(CachedMatterEntity matter) {
        TextView title = findViewById(R.id.matter_detail_title);
        TextView status = findViewById(R.id.matter_detail_status);
        TextView category = findViewById(R.id.matter_detail_category);
        TextView priority = findViewById(R.id.matter_detail_priority);
        TextView description = findViewById(R.id.matter_detail_description);
        TextView due = findViewById(R.id.matter_detail_due);
        TextView revision = findViewById(R.id.matter_detail_revision);
        TextView progress = findViewById(R.id.matter_detail_progress);
        MaterialButton delete = findViewById(R.id.matter_detail_delete);
        MaterialButton restore = findViewById(R.id.matter_detail_restore);

        title.setText(matter.title);
        status.setText("Status: " + matter.status);
        category.setText("Kategori: " + matter.category);
        priority.setText("Prioritas: " + matter.priority);
        description.setText(matter.description == null
                ? "Tidak ada deskripsi."
                : matter.description);
        due.setText(matter.dueAt == null
                ? "Jatuh tempo: tidak tersedia"
                : "Jatuh tempo: " + matter.dueAt);
        revision.setText("Revisi: " + matter.revision);
        progress.setText("Progress tugas: " + matter.progressPercentage + "% (" + matter.completedTasks + "/" + matter.totalTasks + " selesai)");

        String currentUserId =
                ((TuntasApplication) getApplication()).getAppContainer()
                        .getDatabase().userDao().getNow() == null
                        ? null
                        : ((TuntasApplication) getApplication()).getAppContainer()
                        .getDatabase().userDao().getNow().id;
        matterOwner = currentUserId != null
                && currentUserId.equals(matter.ownerUserId);
        MaterialButton taskCreate =
                findViewById(R.id.matter_detail_task_create);
        MaterialButton followUpCreate =
                findViewById(R.id.matter_detail_follow_up_create);
        taskCreate.setEnabled(matterOwner);
        followUpCreate.setEnabled(matterOwner);

        boolean deleted = matter.deletedAt != null;
        delete.setVisibility(deleted ? View.GONE : View.VISIBLE);
        restore.setVisibility(deleted ? View.VISIBLE : View.GONE);
    }
}
