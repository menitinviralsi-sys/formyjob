package id.mfahmifauzy.formyjob.feature.task;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import java.util.ArrayList;
import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;

public class TaskAdapter extends RecyclerView.Adapter<TaskAdapter.ViewHolder> {
    public interface OnTaskClickListener {
        void onTaskClick(CachedTaskEntity task);
    }

    private final OnTaskClickListener listener;
    private final List<CachedTaskEntity> items = new ArrayList<>();

    public TaskAdapter(OnTaskClickListener listener) {
        this.listener = listener;
    }

    public void submit(List<CachedTaskEntity> tasks) {
        items.clear();
        if (tasks != null) {
            items.addAll(tasks);
        }
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_task, parent, false);
        return new ViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull ViewHolder holder, int position) {
        CachedTaskEntity task = items.get(position);
        holder.title.setText(task.title);
        holder.status.setText("Status: " + task.status);
        holder.assignee.setText(task.assigneeUserId == null
                ? "Penanggung jawab: tidak ditetapkan"
                : "Penanggung jawab: " + task.assigneeUserId);
        holder.due.setText(task.dueAt == null
                ? "Jatuh tempo: tidak tersedia"
                : "Jatuh tempo: " + task.dueAt);
        holder.itemView.setOnClickListener(view -> listener.onTaskClick(task));
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    static class ViewHolder extends RecyclerView.ViewHolder {
        final TextView title;
        final TextView status;
        final TextView assignee;
        final TextView due;

        ViewHolder(@NonNull View itemView) {
            super(itemView);
            title = itemView.findViewById(R.id.task_item_title);
            status = itemView.findViewById(R.id.task_item_status);
            assignee = itemView.findViewById(R.id.task_item_assignee);
            due = itemView.findViewById(R.id.task_item_due);
        }
    }
}
