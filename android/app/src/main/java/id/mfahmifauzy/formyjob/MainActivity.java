package id.mfahmifauzy.formyjob;

import android.os.Bundle;
import android.view.View;
import android.widget.TextView;
import android.content.Intent;

import androidx.appcompat.app.AppCompatActivity;
import androidx.fragment.app.Fragment;

import com.google.android.material.bottomnavigation.BottomNavigationView;

import id.mfahmifauzy.formyjob.feature.auth.LoginActivity;
import id.mfahmifauzy.formyjob.feature.dashboard.DashboardFragment;
import id.mfahmifauzy.formyjob.feature.profile.ProfileFragment;
import id.mfahmifauzy.formyjob.feature.workspace.WorkspaceFragment;
import id.mfahmifauzy.formyjob.feature.matter.MatterListFragment;
import id.mfahmifauzy.formyjob.domain.usecase.RestoreSessionUseCase;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;

public class MainActivity extends AppCompatActivity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        TuntasApplication application = (TuntasApplication) getApplication();
        AppContainer container = application.getAppContainer();

        if (container.getSessionRepository() == null
                || !container.getSessionRepository().hasLocalSession()) {
            startActivity(new Intent(this, LoginActivity.class));
            finish();
            return;
        }

        setContentView(R.layout.activity_main);
        SystemBarInsets.apply(this);
        BottomNavigationView navigation = findViewById(R.id.main_bottom_navigation);
        TextView sessionStatus = findViewById(R.id.main_session_status);
        navigation.setOnItemSelectedListener(item -> {
            Fragment fragment;
            int itemId = item.getItemId();
            if (itemId == R.id.nav_workspace) {
                fragment = new WorkspaceFragment();
            } else if (itemId == R.id.nav_profile) {
                fragment = new ProfileFragment();
            } else if (itemId == R.id.nav_matter) {
                fragment = new MatterListFragment();
            } else {
                fragment = new DashboardFragment();
            }
            getSupportFragmentManager()
                    .beginTransaction()
                    .replace(R.id.main_fragment_container, fragment)
                    .commit();
            return true;
        });
        navigation.setSelectedItemId(R.id.nav_dashboard);

        if (container.getConfigurationError() == null) {
            RestoreSessionUseCase restoreUseCase =
                    new RestoreSessionUseCase(container.getSessionRepository());
            container.getExecutor().execute(() -> {
                try {
                    restoreUseCase.execute();
                    runOnUiThread(() ->
                            sessionStatus.setText("Terhubung dan tersinkron"));
                } catch (Exception exception) {
                    runOnUiThread(() ->
                            sessionStatus.setText("Offline â€” cache terbatas"));
                }
            });
        } else {
            sessionStatus.setText("Konfigurasi API belum valid");
        }
    }
}
