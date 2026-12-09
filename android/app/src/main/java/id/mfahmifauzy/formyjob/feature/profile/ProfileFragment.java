package id.mfahmifauzy.formyjob.feature.profile;

import android.content.Intent;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;

import com.google.android.material.button.MaterialButton;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.feature.auth.LoginActivity;
import id.mfahmifauzy.formyjob.feature.personnel.PersonnelManagementActivity;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import java.util.List;

public class ProfileFragment extends Fragment {
    private ProfileViewModel viewModel;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater,
                             @Nullable ViewGroup container,
                             @Nullable Bundle savedInstanceState) {
        return inflater.inflate(R.layout.fragment_profile, container, false);
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        viewModel = new ProfileViewModel(
                ((TuntasApplication) requireActivity().getApplication()).getAppContainer()
        );
        TextView identity = view.findViewById(R.id.profile_identity);
        TextView role = view.findViewById(R.id.profile_role);
        TextView status = view.findViewById(R.id.profile_status);
        TextView connectivity = view.findViewById(R.id.profile_connectivity);
        TextView message = view.findViewById(R.id.profile_message);
        MaterialButton logout = view.findViewById(R.id.profile_logout);
        MaterialButton personnel =
                view.findViewById(R.id.profile_personnel);

        viewModel.getCurrentUser().observe(getViewLifecycleOwner(), user -> {
            if (user == null) {
                identity.setText("Belum ada identitas");
                role.setText("-");
                status.setText("-");
            } else {
                identity.setText(user.email);
                role.setText("Peran: " + user.globalRole);
                status.setText("Status akun: " + user.accountStatus);
            }
            updatePersonnelVisibility(personnel);
        });
        viewModel.getWorkspaces().observe(getViewLifecycleOwner(), workspaces ->
                updatePersonnelVisibility(personnel)
        );
        viewModel.getOnline().observe(getViewLifecycleOwner(), online ->
                connectivity.setText(Boolean.TRUE.equals(online)
                        ? "Terhubung ke server"
                        : "Offline")
        );
        viewModel.getLogoutState().observe(getViewLifecycleOwner(), state -> {
            if (state.status == Resource.Status.LOADING) {
                logout.setEnabled(false);
            } else if (state.status == Resource.Status.SUCCESS
                    || state.status == Resource.Status.ERROR) {
                logout.setEnabled(true);
                message.setText(state.status == Resource.Status.SUCCESS
                        ? "Keluar berhasil."
                        : state.message);
                navigateToLogin();
            }
        });
        logout.setOnClickListener(v -> viewModel.logout());
        personnel.setOnClickListener(v ->
                startActivity(new Intent(
                        requireContext(),
                        PersonnelManagementActivity.class
                ))
        );
    }

    private void navigateToLogin() {
        Intent intent = new Intent(requireContext(), LoginActivity.class);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        startActivity(intent);
        requireActivity().finish();
    }

    private boolean canManagePersonnelInAnyWorkspace(
            List<CachedWorkspaceEntity> workspaces
    ) {
        if (workspaces == null) {
            return false;
        }
        for (CachedWorkspaceEntity workspace : workspaces) {
            if (!"TEAM".equalsIgnoreCase(workspace.workspaceType)
                    || !"ACTIVE".equals(workspace.status)
                    || !workspace.mutationsAllowed) {
                continue;
            }
            if ("OWNER".equals(workspace.organizationPosition)
                    || "MANAGER".equals(workspace.organizationPosition)
                    || "SPV".equals(workspace.organizationPosition)) {
                return true;
            }
        }
        return false;
    }

    private void updatePersonnelVisibility(MaterialButton personnel) {
        personnel.setVisibility(
                viewModel.getCurrentUser().getValue() != null
                        && canManagePersonnelInAnyWorkspace(
                        viewModel.getWorkspaces().getValue()
                )
                        ? View.VISIBLE
                        : View.GONE
        );
    }
}
