package id.mfahmifauzy.formyjob.feature.followup;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import java.util.ArrayList;
import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;

public class FollowUpAdapter extends RecyclerView.Adapter<FollowUpAdapter.ViewHolder> {
    public interface OnFollowUpClickListener {
        void onFollowUpClick(CachedFollowUpEntity followUp);
    }

    private final OnFollowUpClickListener listener;
    private final List<CachedFollowUpEntity> items = new ArrayList<>();

    public FollowUpAdapter(OnFollowUpClickListener listener) {
        this.listener = listener;
    }

    public void submit(List<CachedFollowUpEntity> followUps) {
        items.clear();
        if (followUps != null) {
            items.addAll(followUps);
        }
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_follow_up, parent, false);
        return new ViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull ViewHolder holder, int position) {
        CachedFollowUpEntity followUp = items.get(position);
        holder.note.setText(followUp.note == null
                ? holder.itemView.getContext().getString(R.string.follow_up_label)
                : followUp.note);
        holder.status.setText("Status: " + followUp.status);
        holder.due.setText("Jatuh tempo: " + followUp.dueAt);
        holder.task.setText(followUp.taskId == null
                ? holder.itemView.getContext().getString(R.string.follow_up_task_none)
                : holder.itemView.getContext().getString(
                        R.string.follow_up_task_label,
                        followUp.taskId
                ));
        holder.itemView.setOnClickListener(view -> listener.onFollowUpClick(followUp));
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    static class ViewHolder extends RecyclerView.ViewHolder {
        final TextView note;
        final TextView status;
        final TextView due;
        final TextView task;

        ViewHolder(@NonNull View itemView) {
            super(itemView);
            note = itemView.findViewById(R.id.follow_up_item_note);
            status = itemView.findViewById(R.id.follow_up_item_status);
            due = itemView.findViewById(R.id.follow_up_item_due);
            task = itemView.findViewById(R.id.follow_up_item_task);
        }
    }
}
