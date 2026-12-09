package id.mfahmifauzy.formyjob.feature.matter;

import android.content.Intent;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import com.google.android.material.floatingactionbutton.FloatingActionButton;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;

public class MatterListFragment extends Fragment {
    private MatterViewModel viewModel;
    private MatterAdapter adapter;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater,
                             @Nullable ViewGroup container,
                             @Nullable Bundle savedInstanceState) {
        return inflater.inflate(R.layout.fragment_matter_list, container, false);
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        AppContainer appContainer =
                ((TuntasApplication) requireActivity().getApplication()).getAppContainer();
        viewModel = new MatterViewModel(appContainer);

        RecyclerView recyclerView = view.findViewById(R.id.matter_recycler);
        SwipeRefreshLayout refreshLayout = view.findViewById(R.id.matter_refresh);
        TextView emptyView = view.findViewById(R.id.matter_empty);
        TextView errorView = view.findViewById(R.id.matter_error);
        TextView offlineView = view.findViewById(R.id.matter_offline);
        EditText search = view.findViewById(R.id.matter_search);
        FloatingActionButton createButton = view.findViewById(R.id.matter_create);

        adapter = new MatterAdapter(matter -> {
            Intent intent = new Intent(requireContext(), MatterDetailActivity.class);
            intent.putExtra(MatterDetailActivity.EXTRA_MATTER_ID, matter.id);
            startActivity(intent);
        });
        recyclerView.setLayoutManager(new LinearLayoutManager(requireContext()));
        recyclerView.setAdapter(adapter);

        viewModel.getMatters().observe(getViewLifecycleOwner(), matters -> {
            adapter.submit(matters);
            emptyView.setVisibility(
                    matters == null || matters.isEmpty()
                            ? View.VISIBLE
                            : View.GONE
            );
        });
        viewModel.getRefreshState().observe(getViewLifecycleOwner(), state -> {
            refreshLayout.setRefreshing(state.status == Resource.Status.LOADING);
            if (state.status == Resource.Status.ERROR) {
                errorView.setText(state.message);
                errorView.setVisibility(View.VISIBLE);
            } else {
                errorView.setVisibility(View.GONE);
            }
        });
        viewModel.getOnline().observe(getViewLifecycleOwner(), online -> {
            boolean isOnline = Boolean.TRUE.equals(online);
            offlineView.setVisibility(isOnline ? View.GONE : View.VISIBLE);
            createButton.setEnabled(true);
            createButton.setAlpha(1f);
        });

        refreshLayout.setOnRefreshListener(viewModel::refresh);
        search.addTextChangedListener(new android.text.TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override public void onTextChanged(CharSequence s, int start, int before, int count) {
                viewModel.setFilters(null, null, null, s == null ? null : s.toString());
            }
            @Override public void afterTextChanged(android.text.Editable s) {}
        });
        createButton.setOnClickListener(v ->
                startActivity(new Intent(requireContext(), MatterCreateActivity.class))
        );
        viewModel.refresh();
    }
}
