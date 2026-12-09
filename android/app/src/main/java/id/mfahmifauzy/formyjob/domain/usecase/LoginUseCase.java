package id.mfahmifauzy.formyjob.domain.usecase;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.data.repository.SessionRepository;

public class LoginUseCase {
    private final SessionRepository repository;

    public LoginUseCase(SessionRepository repository) {
        this.repository = repository;
    }

    public SessionRepository.SessionSnapshot execute(
            String email,
            String password,
            boolean rememberSession
    ) throws AppError {
        return repository.login(email, password, rememberSession);
    }
}
