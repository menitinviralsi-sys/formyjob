package id.mfahmifauzy.formyjob.feature.auth;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;
import java.util.concurrent.Executor;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.repository.InvitationRepository;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;

public class InvitationAcceptanceViewModel extends ViewModel {
    private final InvitationRepository repository;
    private final Executor executor;
    private final MutableLiveData<Resource<String>> otpState =
            new MutableLiveData<>();
    private final MutableLiveData<Resource<String>> grantState =
            new MutableLiveData<>();
    private final MutableLiveData<Resource<List<InvitationDto>>> invitationsState =
            new MutableLiveData<>();
    private final MutableLiveData<Resource<String>> acceptState =
            new MutableLiveData<>();

    public InvitationAcceptanceViewModel(
            InvitationRepository repository,
            Executor executor
    ) {
        this.repository = repository;
        this.executor = executor;
    }

    public LiveData<Resource<String>> getOtpState() {
        return otpState;
    }

    public LiveData<Resource<String>> getGrantState() {
        return grantState;
    }

    public LiveData<Resource<List<InvitationDto>>> getInvitationsState() {
        return invitationsState;
    }

    public LiveData<Resource<String>> getAcceptState() {
        return acceptState;
    }

    public void requestOtp(String email) {
        if (failIfServiceUnavailable(otpState)) {
            return;
        }
        otpState.postValue(Resource.loading());
        executor.execute(() -> {
            try {
                repository.requestInvitationOtp(email);
                otpState.postValue(Resource.success(
                        "Kode undangan telah dikirim jika undangan tersedia."
                ));
            } catch (AppError error) {
                otpState.postValue(Resource.error(error.getMessage()));
            }
        });
    }

    public void verifyOtp(String email, String otp) {
        if (failIfServiceUnavailable(grantState)) {
            return;
        }
        grantState.postValue(Resource.loading());
        executor.execute(() -> {
            try {
                String grantId = repository.verifyInvitationOtp(email, otp);
                if (grantId.isEmpty()) {
                    grantState.postValue(Resource.error(
                            "Grant verifikasi tidak diterima."
                    ));
                    return;
                }
                grantState.postValue(Resource.success(grantId));
                List<InvitationDto> invitations =
                        repository.available(email, grantId);
                invitationsState.postValue(Resource.success(invitations));
            } catch (AppError error) {
                grantState.postValue(Resource.error(error.getMessage()));
            }
        });
    }

    public void accept(
            String email,
            String password,
            String confirmPassword,
            String grantId,
            String invitationId
    ) {
        if (failIfServiceUnavailable(acceptState)) {
            return;
        }
        acceptState.postValue(Resource.loading());
        executor.execute(() -> {
            try {
                repository.accept(
                        invitationId,
                        email,
                        password,
                        confirmPassword,
                        grantId
                );
                acceptState.postValue(Resource.success("Undangan diterima."));
            } catch (AppError error) {
                acceptState.postValue(Resource.error(error.getMessage()));
            }
        });
    }

    private <T> boolean failIfServiceUnavailable(
            MutableLiveData<Resource<T>> state
    ) {
        if (repository != null && executor != null) {
            return false;
        }
        state.setValue(Resource.error("Konfigurasi API belum tersedia."));
        return true;
    }
}
