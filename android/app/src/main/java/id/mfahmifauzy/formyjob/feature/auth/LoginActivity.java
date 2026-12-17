package id.mfahmifauzy.formyjob.feature.auth;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.CheckBox;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.google.android.material.button.MaterialButton;
import com.google.android.material.progressindicator.CircularProgressIndicator;
import com.google.android.material.textfield.TextInputEditText;
import com.google.android.material.textfield.TextInputLayout;

import id.mfahmifauzy.formyjob.MainActivity;
import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.core.common.LoginInputValidator;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.feature.update.AppUpdateUiController;

public class LoginActivity extends AppCompatActivity {
    private AuthViewModel viewModel;
    private AppUpdateUiController updateUiController;
    private TextInputLayout emailLayout;
    private TextInputLayout passwordLayout;
    private TextInputEditText emailInput;
    private TextInputEditText passwordInput;
    private CheckBox rememberSession;
    private MaterialButton loginButton;
    private CircularProgressIndicator progress;
    private TextView errorText;
    private MaterialButton registerButton;
    private MaterialButton invitationButton;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_login);
        SystemBarInsets.apply(this);

        emailLayout = findViewById(R.id.login_email_layout);
        passwordLayout = findViewById(R.id.login_password_layout);
        emailInput = findViewById(R.id.login_email);
        passwordInput = findViewById(R.id.login_password);
        rememberSession = findViewById(R.id.login_remember_session);
        loginButton = findViewById(R.id.login_button);
        progress = findViewById(R.id.login_progress);
        errorText = findViewById(R.id.login_error);
        registerButton = findViewById(R.id.login_register);
        invitationButton = findViewById(R.id.login_invitation);

        TuntasApplication application = (TuntasApplication) getApplication();
        AppContainer container = application.getAppContainer();
        viewModel = new AuthViewModel(container);
        updateUiController = new AppUpdateUiController(
                this,
                container.getAppUpdateCoordinator(),
                container.getInstallerProtectionRegistry()
        );
        updateUiController.bind();

        loginButton.setOnClickListener(view -> submit());
        registerButton.setOnClickListener(view ->
                startActivity(new Intent(
                        this,
                        RegistrationActivity.class
                ))
        );
        invitationButton.setOnClickListener(view ->
                startActivity(new Intent(
                        this,
                        InvitationAcceptanceActivity.class
                ))
        );
        viewModel.getLoginState().observe(this, state -> {
            if (state.status == Resource.Status.LOADING) {
                setLoading(true);
                errorText.setVisibility(View.GONE);
            } else if (state.status == Resource.Status.ERROR) {
                setLoading(false);
                errorText.setText(state.message);
                errorText.setVisibility(View.VISIBLE);
            } else if (state.status == Resource.Status.SUCCESS) {
                setLoading(false);
                Intent intent = new Intent(this, MainActivity.class);
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
                startActivity(intent);
                finish();
            }
        });
    }

    private void submit() {
        String email = emailInput.getText() == null ? "" : emailInput.getText().toString().trim();
        String password = passwordInput.getText() == null ? "" : passwordInput.getText().toString();
        boolean valid = true;
        String emailError = LoginInputValidator.validateEmail(email);
        if (emailError != null) {
            emailLayout.setError(emailError);
            valid = false;
        } else {
            emailLayout.setError(null);
        }
        String passwordError = LoginInputValidator.validatePassword(password);
        if (passwordError != null) {
            passwordLayout.setError(passwordError);
            valid = false;
        } else {
            passwordLayout.setError(null);
        }
        if (!valid) {
            return;
        }
        viewModel.login(email, password, rememberSession.isChecked());
    }

    private void setLoading(boolean loading) {
        loginButton.setEnabled(!loading);
        emailInput.setEnabled(!loading);
        passwordInput.setEnabled(!loading);
        rememberSession.setEnabled(!loading);
        progress.setVisibility(loading ? View.VISIBLE : View.GONE);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (updateUiController != null) {
            updateUiController.onResume();
        }
    }

    @Override
    protected void onPause() {
        if (updateUiController != null) {
            updateUiController.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (updateUiController != null) {
            updateUiController.onDestroy();
        }
        super.onDestroy();
    }
}
