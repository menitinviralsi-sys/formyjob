package id.mfahmifauzy.formyjob.feature.workspace;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import java.util.ArrayList;
import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;

public class WorkspaceAdapter extends RecyclerView.Adapter<WorkspaceAdapter.ViewHolder> {
    public interface Listener {
        void onWorkspaceSelected(CachedWorkspaceEntity workspace);
    }

    private final Listener listener;
    private final List<CachedWorkspaceEntity> items = new ArrayList<>();

    public WorkspaceAdapter(Listener listener) {
        this.listener = listener;
    }

    public void submit(List<CachedWorkspaceEntity> workspaces) {
        items.clear();
        if (workspaces != null) {
            items.addAll(workspaces);
        }
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_workspace, parent, false);
        return new ViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull ViewHolder holder, int position) {
        holder.bind(items.get(position), listener);
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    static class ViewHolder extends RecyclerView.ViewHolder {
        final TextView name;
        final TextView type;
        final TextView status;

        ViewHolder(@NonNull View itemView) {
            super(itemView);
            name = itemView.findViewById(R.id.workspace_item_name);
            type = itemView.findViewById(R.id.workspace_item_type);
            status = itemView.findViewById(R.id.workspace_item_status);
        }

        void bind(CachedWorkspaceEntity workspace, Listener listener) {
            name.setText(workspace.name);
            String typeText = "PERSONAL".equalsIgnoreCase(workspace.workspaceType)
                    ? "Workspace Personal"
                    : "Workspace Tim";
            if (workspace.workspaceRole != null) {
                typeText = typeText + " â€¢ " + workspace.workspaceRole;
            }
            type.setText(typeText);
            status.setText("Status: " + workspace.status);
            itemView.setOnClickListener(view -> listener.onWorkspaceSelected(workspace));
        }
    }
}
