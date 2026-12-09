package id.mfahmifauzy.formyjob.feature.matter;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import java.util.ArrayList;
import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;

public class MatterAdapter extends RecyclerView.Adapter<MatterAdapter.ViewHolder> {
    public interface Listener {
        void onMatterSelected(CachedMatterEntity matter);
    }

    private final Listener listener;
    private final List<CachedMatterEntity> items = new ArrayList<>();

    public MatterAdapter(Listener listener) {
        this.listener = listener;
    }

    public void submit(List<CachedMatterEntity> matters) {
        items.clear();
        if (matters != null) {
            items.addAll(matters);
        }
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_matter, parent, false);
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
        final TextView title;
        final TextView category;
        final TextView status;
        final TextView progress;

        ViewHolder(@NonNull View itemView) {
            super(itemView);
            title = itemView.findViewById(R.id.matter_item_title);
            category = itemView.findViewById(R.id.matter_item_category);
            status = itemView.findViewById(R.id.matter_item_status);
            progress = itemView.findViewById(R.id.matter_item_progress);
        }

        void bind(CachedMatterEntity matter, Listener listener) {
            title.setText(matter.title);
            category.setText(matter.category + " â€¢ " + matter.priority);
            status.setText(matter.status);
            progress.setText(matter.progressPercentage + "%");
            itemView.setOnClickListener(view -> listener.onMatterSelected(matter));
        }
    }
}
