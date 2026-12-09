package id.mfahmifauzy.formyjob.feature.personnel;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import java.util.ArrayList;
import java.util.List;

import com.google.android.material.button.MaterialButton;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;

public class InvitationAdapter
        extends RecyclerView.Adapter<InvitationAdapter.ViewHolder> {
    public interface Actions {
        void resend(InvitationDto invitation);
        void revoke(InvitationDto invitation);
    }

    private final Actions actions;
    private final List<InvitationDto> items = new ArrayList<>();

    public InvitationAdapter(Actions actions) {
        this.actions = actions;
    }

    public void submit(List<InvitationDto> invitations) {
        items.clear();
        if (invitations != null) {
            items.addAll(invitations);
        }
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public ViewHolder onCreateViewHolder(
            @NonNull ViewGroup parent,
            int viewType
    ) {
        View view = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_invitation, parent, false);
        return new ViewHolder(view);
    }

    @Override
    public void onBindViewHolder(
            @NonNull ViewHolder holder,
            int position
    ) {
        InvitationDto invitation = items.get(position);
        holder.email.setText(invitation.email_normalized);
        holder.type.setText(
                "Tipe: " + invitation.invitation_type
                        + " | Role: " + invitation.global_role
        );
        holder.status.setText("Status: " + invitation.status);
        boolean pending = "PENDING".equals(invitation.status);
        holder.resend.setEnabled(pending);
        holder.revoke.setEnabled(pending);
        holder.resend.setOnClickListener(
                view -> actions.resend(invitation)
        );
        holder.revoke.setOnClickListener(
                view -> actions.revoke(invitation)
        );
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    static class ViewHolder extends RecyclerView.ViewHolder {
        final TextView email;
        final TextView type;
        final TextView status;
        final MaterialButton resend;
        final MaterialButton revoke;

        ViewHolder(@NonNull View itemView) {
            super(itemView);
            email = itemView.findViewById(R.id.invitation_email);
            type = itemView.findViewById(R.id.invitation_type);
            status = itemView.findViewById(R.id.invitation_status);
            resend = itemView.findViewById(R.id.invitation_resend);
            revoke = itemView.findViewById(R.id.invitation_revoke);
        }
    }
}
