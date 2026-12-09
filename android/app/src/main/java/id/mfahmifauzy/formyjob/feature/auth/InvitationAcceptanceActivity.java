package id.mfahmifauzy.formyjob.feature.auth;

import android.os.Bundle;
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

import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.LoginInputValidator;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;

public class InvitationAcceptanceActivity extends AppCompatActivity {
    private boolean submitting;
    private String grantId = "";
    private String invitationId = "";

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_invitation_acceptance);
        SystemBarInsets.apply(this);

        MaterialToolbar toolbar = findViewById(R.id.invitation_acceptance_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        TextInputLayout emailLayout = findViewById(R.id.invitation_email_layout);
        TextInputEditText email = findViewById(R.id.invitation_email);
        TextInputEditText otp = findViewById(R.id.invitation_otp);
        TextInputLayout passwordLayout = findViewById(R.id.invitation_password_layout);
        TextInputLayout confirmLayout = findViewById(R.id.invitation_confirm_layout);
        TextInputEditText password = findViewById(R.id.invitation_password);
        TextInputEditText confirmPassword =
                findViewById(R.id.invitation_confirm_password);
        MaterialButton sendOtp = findViewById(R.id.invitation_send_otp);
        MaterialButton verify = findViewById(R.id.invitation_verify);
        MaterialButton accept = findViewById(R.id.invitation_accept);
        TextView invitationList = findViewById(R.id.invitation_list);
        TextView message = findViewById(R.id.invitation_message);
        CircularProgressIndicator progress =
                findViewById(R.id.invitation_progress);

        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        InvitationAcceptanceViewModel viewModel =
                new InvitationAcceptanceViewModel(
                        container.getInvitationRepository(),
                        container.getExecutor()
                );

        sendOtp.setOnClickListener(view -> {
            String emailText = email.getText() == null
                    ? "" : email.getText().toString().trim();
            String error = LoginInputValidator.validateEmail(emailText);
            if (error != null) {
                emailLayout.setError(error);
                return;
            }
            emailLayout.setError(null);
            viewModel.requestOtp(emailText);
        });

        verify.setOnClickListener(view -> {
            String emailText = email.getText() == null
                    ? "" : email.getText().toString().trim();
            String otpText = otp.getText() == null
                    ? "" : otp.getText().toString().trim();
            if (otpText.length() < 6) {
                message.setText("Kode OTP minimal 6 digit.");
                message.setVisibility(View.VISIBLE);
                return;
            }
            viewModel.verifyOtp(emailText, otpText);
        });

        viewModel.getOtpState().observe(this, state -> {
            setLoading(progress, state.status == Resource.Status.LOADING);
            if (state.status == Resource.Status.ERROR) {
                showMessage(message, state.message);
            } else if (state.status == Resource.Status.SUCCESS) {
                showMessage(message, state.data);
                sendOtp.setEnabled(false);
            }
        });
        viewModel.getGrantState().observe(this, state -> {
            setLoading(progress, state.status == Resource.Status.LOADING);
            if (state.status == Resource.Status.ERROR) {
                showMessage(message, state.message);
            } else if (state.status == Resource.Status.SUCCESS) {
                grantId = state.data;
            }
        });
        viewModel.getInvitationsState().observe(this, state -> {
            if (state.status == Resource.Status.SUCCESS) {
                renderInvitations(state.data, invitationList);
            } else if (state.status == Resource.Status.ERROR) {
                showMessage(message, state.message);
            }
        });
        viewModel.getAcceptState().observe(this, state -> {
            if (state.status == Resource.Status.LOADING) {
                submitting = true;
                accept.setEnabled(false);
                setLoading(progress, true);
            } else {
                submitting = false;
                accept.setEnabled(true);
                setLoading(progress, false);
                if (state.status == Resource.Status.ERROR) {
                    showMessage(message, state.message);
                } else if (state.status == Resource.Status.SUCCESS) {
                    showMessage(message, state.data);
                    finish();
                }
            }
        });

        accept.setOnClickListener(view -> {
            if (submitting) {
                return;
            }
            String emailText = email.getText() == null
                    ? "" : email.getText().toString().trim();
            String passwordText = password.getText() == null
                    ? "" : password.getText().toString();
            String confirmText = confirmPassword.getText() == null
                    ? "" : confirmPassword.getText().toString();
            if (TextUtils.isEmpty(grantId) || TextUtils.isEmpty(invitationId)) {
                showMessage(message, "Verifikasi email dan pilih undangan terlebih dahulu.");
                return;
            }
            if (passwordText.length() < 12) {
                passwordLayout.setError("Password minimal 12 karakter.");
                return;
            }
            passwordLayout.setError(null);
            if (!TextUtils.equals(passwordText, confirmText)) {
                confirmLayout.setError("Konfirmasi password tidak sama.");
                return;
            }
            confirmLayout.setError(null);
            viewModel.accept(
                    emailText,
                    passwordText,
                    confirmText,
                    grantId,
                    invitationId
            );
        });
    }

    private void renderInvitations(
            List<InvitationDto> invitations,
            TextView invitationList
    ) {
        if (invitations == null || invitations.isEmpty()) {
            invitationList.setText("Tidak ada undangan untuk email ini.");
            invitationList.setVisibility(View.VISIBLE);
            invitationId = "";
            return;
        }
        InvitationDto invitation = invitations.get(0);
        invitationId = invitation.id;
        invitationList.setText(
                "Undangan " + invitation.invitation_type
                        + " untuk workspace " + invitation.team_workspace_id
        );
        invitationList.setVisibility(View.VISIBLE);
    }

    private void setLoading(
            CircularProgressIndicator progress,
            boolean loading
    ) {
        progress.setVisibility(loading ? View.VISIBLE : View.GONE);
    }

    private void showMessage(TextView message, String text) {
        message.setText(text);
        message.setVisibility(View.VISIBLE);
    }
}
