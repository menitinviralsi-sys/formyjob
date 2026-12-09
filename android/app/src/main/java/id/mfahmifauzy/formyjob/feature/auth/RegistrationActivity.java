package id.mfahmifauzy.formyjob.feature.auth;

import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.TextUtils;
import android.view.View;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.progressindicator.CircularProgressIndicator;
import com.google.android.material.textfield.TextInputEditText;
import com.google.android.material.textfield.TextInputLayout;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.LoginInputValidator;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;

public class RegistrationActivity extends AppCompatActivity {
    private boolean submitting;
    private int cooldownSeconds;
    private final Handler cooldownHandler = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_registration);
        SystemBarInsets.apply(this);

        MaterialToolbar toolbar =
                findViewById(R.id.registration_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        TextInputLayout emailLayout =
                findViewById(R.id.registration_email_layout);
        TextInputLayout passwordLayout =
                findViewById(R.id.registration_password_layout);
        TextInputLayout confirmLayout =
                findViewById(R.id.registration_confirm_password_layout);
        TextInputEditText email =
                findViewById(R.id.registration_email);
        TextInputEditText otp =
                findViewById(R.id.registration_otp);
        TextInputEditText password =
                findViewById(R.id.registration_password);
        TextInputEditText confirmPassword =
                findViewById(R.id.registration_confirm_password);
        MaterialButton sendOtp =
                findViewById(R.id.registration_send_otp);
        MaterialButton submit =
                findViewById(R.id.registration_submit);
        TextView message =
                findViewById(R.id.registration_message);
        CircularProgressIndicator progress =
                findViewById(R.id.registration_progress);

        AppContainer container =
                ((TuntasApplication) getApplication())
                        .getAppContainer();
        RegistrationViewModel viewModel =
                new RegistrationViewModel(container);

        viewModel.getOtpState().observe(this, state -> {
            if (state.status == id.mfahmifauzy.formyjob.core.common.Resource.Status.LOADING) {
                progress.setVisibility(View.VISIBLE);
                sendOtp.setEnabled(false);
            } else {
                progress.setVisibility(View.GONE);
                if (state.status == id.mfahmifauzy.formyjob.core.common.Resource.Status.ERROR) {
                    sendOtp.setEnabled(cooldownSeconds == 0);
                    message.setText(state.message);
                    message.setVisibility(View.VISIBLE);
                } else if (state.status == id.mfahmifauzy.formyjob.core.common.Resource.Status.SUCCESS) {
                    message.setText(state.data);
                    message.setVisibility(View.VISIBLE);
                    startOtpCooldown(sendOtp);
                }
            }
        });
        viewModel.getRegistrationState().observe(this, state -> {
            if (state.status == id.mfahmifauzy.formyjob.core.common.Resource.Status.LOADING) {
                submitting = true;
                submit.setEnabled(false);
                progress.setVisibility(View.VISIBLE);
            } else {
                submitting = false;
                submit.setEnabled(true);
                progress.setVisibility(View.GONE);
                if (state.status == id.mfahmifauzy.formyjob.core.common.Resource.Status.ERROR) {
                    message.setText(state.message);
                    message.setVisibility(View.VISIBLE);
                } else if (state.status == id.mfahmifauzy.formyjob.core.common.Resource.Status.SUCCESS) {
                    message.setText("Pendaftaran berhasil. Silakan masuk.");
                    message.setVisibility(View.VISIBLE);
                    finish();
                }
            }
        });

        sendOtp.setOnClickListener(view -> {
            String emailText =
                    email.getText() == null
                            ? ""
                            : email.getText().toString().trim();
            String emailError =
                    LoginInputValidator.validateEmail(emailText);
            if (emailError != null) {
                emailLayout.setError(emailError);
                return;
            }
            emailLayout.setError(null);
            viewModel.requestOtp(emailText);
        });

        submit.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            String emailText =
                    email.getText() == null
                            ? ""
                            : email.getText().toString().trim();
            String otpText =
                    otp.getText() == null
                            ? ""
                            : otp.getText().toString().trim();
            String passwordText =
                    password.getText() == null
                            ? ""
                            : password.getText().toString();
            String confirmText =
                    confirmPassword.getText() == null
                            ? ""
                            : confirmPassword.getText().toString();

            String emailError =
                    LoginInputValidator.validateEmail(emailText);
            if (emailError != null) {
                emailLayout.setError(emailError);
                return;
            }
            emailLayout.setError(null);
            if (otpText.length() < 6) {
                message.setText("Kode OTP minimal 6 digit.");
                message.setVisibility(View.VISIBLE);
                return;
            }
            if (passwordText.length() < 12) {
                passwordLayout.setError(
                        "Password minimal 12 karakter."
                );
                return;
            }
            passwordLayout.setError(null);
            if (!TextUtils.equals(passwordText, confirmText)) {
                confirmLayout.setError(
                        "Konfirmasi password tidak sama."
                );
                return;
            }
            confirmLayout.setError(null);
            viewModel.register(
                    emailText,
                    otpText,
                    passwordText,
                    confirmText
            );
        });
    }

    private void startOtpCooldown(MaterialButton sendOtp) {
        cooldownSeconds = 60;
        sendOtp.setEnabled(false);
        cooldownHandler.postDelayed(new Runnable() {
            @Override
            public void run() {
                cooldownSeconds--;
                if (cooldownSeconds <= 0) {
                    cooldownSeconds = 0;
                    sendOtp.setEnabled(true);
                    sendOtp.setText("Kirim OTP");
                    return;
                }
                sendOtp.setText(
                        "Kirim ulang dalam " + cooldownSeconds + " dtk"
                );
                cooldownHandler.postDelayed(this, 1000);
            }
        }, 1000);
    }
}
