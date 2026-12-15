package id.mfahmifauzy.formyjob.feature.auth;

import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationResponse;

public class RegistrationViewModel extends ViewModel {
    private final AppContainer container;
    private final MutableLiveData<Resource<String>> otpState =
            new MutableLiveData<>(Resource.idle());
    private final MutableLiveData<Resource<RegistrationResponse>> registrationState =
            new MutableLiveData<>(Resource.idle());

    public RegistrationViewModel(AppContainer container) {
        this.container = container;
    }

    public MutableLiveData<Resource<String>> getOtpState() {
        return otpState;
    }

    public MutableLiveData<Resource<RegistrationResponse>> getRegistrationState() {
        return registrationState;
    }

    public void requestOtp(String email) {
        if (failIfServiceUnavailable(otpState)) {
            return;
        }
        otpState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                container.getSessionRepository()
                        .requestRegistrationOtp(email);
                otpState.postValue(Resource.success("OTP telah dikirim."));
            } catch (Exception exception) {
                otpState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Permintaan OTP gagal."
                                : exception.getMessage()
                ));
            }
        });
    }

    public void verifyOtp(String email, String otp) {
        if (failIfServiceUnavailable(otpState)) {
            return;
        }
        otpState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                container.getSessionRepository()
                        .verifyRegistrationOtp(email, otp);
                otpState.postValue(Resource.success("OTP terverifikasi."));
            } catch (Exception exception) {
                otpState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "OTP tidak valid."
                                : exception.getMessage()
                ));
            }
        });
    }

    public void register(
            String email,
            String otp,
            String password,
            String confirmPassword
    ) {
        if (failIfServiceUnavailable(registrationState)) {
            return;
        }
        registrationState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                RegistrationResponse response =
                        container.getSessionRepository().registerAccount(
                                email,
                                otp,
                                password,
                                confirmPassword
                        );
                registrationState.postValue(Resource.success(response));
            } catch (Exception exception) {
                registrationState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Pendaftaran gagal."
                                : exception.getMessage()
                ));
            }
        });
    }

    private <T> boolean failIfServiceUnavailable(
            MutableLiveData<Resource<T>> state
    ) {
        if (container.getSessionRepository() != null) {
            return false;
        }
        state.setValue(Resource.error("Konfigurasi API belum tersedia."));
        return true;
    }
}
