package id.mfahmifauzy.formyjob.feature.auth;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.repository.SessionRepository;
import id.mfahmifauzy.formyjob.domain.usecase.LoginUseCase;

public class AuthViewModel extends ViewModel {
    private final LoginUseCase loginUseCase;
    private final AppContainer container;
    private final MutableLiveData<Resource<SessionRepository.SessionSnapshot>> loginState =
            new MutableLiveData<>(Resource.idle());

    public AuthViewModel(AppContainer container) {
        this.container = container;
        if (container.getSessionRepository() == null) {
            loginUseCase = null;
        } else {
            loginUseCase = new LoginUseCase(container.getSessionRepository());
        }
    }

    public LiveData<Resource<SessionRepository.SessionSnapshot>> getLoginState() {
        return loginState;
    }

    public void login(String email, String password, boolean rememberSession) {
        if (email == null || email.trim().isEmpty()
                || password == null || password.isEmpty()) {
            loginState.setValue(Resource.error("Email dan password wajib diisi."));
            return;
        }
        if (container.getConfigurationError() != null) {
            loginState.setValue(Resource.error(container.getConfigurationError().getMessage()));
            return;
        }
        if (loginUseCase == null) {
            loginState.setValue(Resource.error("Layanan autentikasi belum tersedia."));
            return;
        }
        loginState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                SessionRepository.SessionSnapshot snapshot =
                        loginUseCase.execute(email, password, rememberSession);
                loginState.postValue(Resource.success(snapshot));
            } catch (AppError error) {
                loginState.postValue(Resource.error(error.getMessage()));
            }
        });
    }
}
