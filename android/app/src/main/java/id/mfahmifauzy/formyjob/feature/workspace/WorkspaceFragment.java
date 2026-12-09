package id.mfahmifauzy.formyjob.feature.workspace;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import android.widget.EditText;

import androidx.appcompat.app.AlertDialog;
import com.google.android.material.button.MaterialButton;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;

public class WorkspaceFragment extends Fragment {
    private WorkspaceViewModel viewModel;
    private WorkspaceAdapter adapter;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater,
                             @Nullable ViewGroup container,
                             @Nullable Bundle savedInstanceState) {
        return inflater.inflate(R.layout.fragment_workspace, container, false);
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        AppContainer appContainer =
                ((TuntasApplication) requireActivity().getApplication()).getAppContainer();
        viewModel = new WorkspaceViewModel(appContainer);

        RecyclerView recyclerView = view.findViewById(R.id.workspace_recycler);
        SwipeRefreshLayout refreshLayout = view.findViewById(R.id.workspace_refresh);
        TextView emptyView = view.findViewById(R.id.workspace_empty);
        TextView errorView = view.findViewById(R.id.workspace_error);

        adapter = new WorkspaceAdapter(workspace -> {
            viewModel.selectWorkspace(workspace);
            errorView.setText("Workspace aktif: " + workspace.name);
            errorView.setVisibility(View.VISIBLE);
        });
        recyclerView.setLayoutManager(new LinearLayoutManager(requireContext()));
        recyclerView.setAdapter(adapter);

        viewModel.getWorkspaces().observe(getViewLifecycleOwner(), workspaces -> {
            adapter.submit(workspaces);
            emptyView.setVisibility(
                    workspaces == null || workspaces.isEmpty()
                            ? View.VISIBLE
                            : View.GONE
            );
        });
        viewModel.getRefreshState().observe(getViewLifecycleOwner(), state -> {
            refreshLayout.setRefreshing(state.status == Resource.Status.LOADING);
            if (state.status == Resource.Status.ERROR) {
                errorView.setText(state.message);
                errorView.setVisibility(View.VISIBLE);
            } else if (state.status == Resource.Status.SUCCESS) {
                errorView.setVisibility(View.GONE);
            }
        });
        refreshLayout.setOnRefreshListener(viewModel::refresh);
        MaterialButton createOrganization =
                view.findViewById(R.id.workspace_create_organization);
        createOrganization.setOnClickListener(createView -> {
            EditText nameInput = new EditText(requireContext());
            nameInput.setHint("Nama organisasi");
            new AlertDialog.Builder(requireContext())
                    .setTitle("Daftarkan Perusahaan")
                    .setView(nameInput)
                    .setNegativeButton("Batal", null)
                    .setPositiveButton("Buat", (dialog, which) -> {
                        String name = nameInput.getText().toString().trim();
                        if (name.isEmpty()) {
                            errorView.setText("Nama organisasi wajib diisi.");
                            errorView.setVisibility(View.VISIBLE);
                            return;
                        }
                        createOrganization.setEnabled(false);
                        appContainer.getExecutor().execute(() -> {
                            try {
                                appContainer.getWorkspaceRepository()
                                        .createOrganization(name);
                                requireActivity().runOnUiThread(() -> {
                                    createOrganization.setEnabled(true);
                                    viewModel.refresh();
                                });
                            } catch (Exception exception) {
                                requireActivity().runOnUiThread(() -> {
                                    createOrganization.setEnabled(true);
                                    errorView.setText(exception.getMessage());
                                    errorView.setVisibility(View.VISIBLE);
                                });
                            }
                        });
                    })
                    .show();
        });
    }
}
