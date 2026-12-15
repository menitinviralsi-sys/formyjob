package id.mfahmifauzy.formyjob;

import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.concurrent.atomic.AtomicReference;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationResponse;
import id.mfahmifauzy.formyjob.feature.auth.InvitationAcceptanceViewModel;
import id.mfahmifauzy.formyjob.feature.auth.RegistrationViewModel;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

@RunWith(AndroidJUnit4.class)
public class BackendUnavailableViewModelInstrumentedTest {
    @Test
    public void registrationReportsMissingApiForOtpAndAccountActions() {
        AtomicReference<Resource<?>> otpState = new AtomicReference<>();
        AtomicReference<Resource<?>> registrationState = new AtomicReference<>();

        InstrumentationRegistry.getInstrumentation().runOnMainSync(() -> {
            AppContainer container = getAppContainer();
            RegistrationViewModel viewModel =
                    new RegistrationViewModel(container);
            viewModel.requestOtp("demo@example.test");
            otpState.set(viewModel.getOtpState().getValue());
            viewModel.verifyOtp("demo@example.test", "123456");
            otpState.set(viewModel.getOtpState().getValue());
            viewModel.register(
                    "",
                    "",
                    "",
                    ""
            );
            registrationState.set(
                    viewModel.getRegistrationState().getValue()
            );
        });

        assertUnavailable(otpState.get());
        assertUnavailable(registrationState.get());
    }

    @Test
    public void invitationActionsReportMissingApiWithoutCrashing() {
        AtomicReference<Resource<?>> otpState = new AtomicReference<>();
        AtomicReference<Resource<?>> grantState = new AtomicReference<>();
        AtomicReference<Resource<?>> acceptState = new AtomicReference<>();

        InstrumentationRegistry.getInstrumentation().runOnMainSync(() -> {
            AppContainer container = getAppContainer();
            InvitationAcceptanceViewModel viewModel =
                    new InvitationAcceptanceViewModel(
                            container.getInvitationRepository(),
                            container.getExecutor()
                    );
            viewModel.requestOtp("demo@example.test");
            otpState.set(viewModel.getOtpState().getValue());
            viewModel.verifyOtp("demo@example.test", "123456");
            grantState.set(viewModel.getGrantState().getValue());
            viewModel.accept(
                    "",
                    "",
                    "",
                    "",
                    ""
            );
            acceptState.set(viewModel.getAcceptState().getValue());
        });

        assertUnavailable(otpState.get());
        assertUnavailable(grantState.get());
        assertUnavailable(acceptState.get());
    }

    private static AppContainer getAppContainer() {
        TuntasApplication application =
                (TuntasApplication) ApplicationProvider.getApplicationContext();
        return application.getAppContainer();
    }

    private static void assertUnavailable(Resource<?> state) {
        assertNotNull(state);
        assertEquals(Resource.Status.ERROR, state.status);
        assertEquals("Konfigurasi API belum tersedia.", state.message);
    }
}
