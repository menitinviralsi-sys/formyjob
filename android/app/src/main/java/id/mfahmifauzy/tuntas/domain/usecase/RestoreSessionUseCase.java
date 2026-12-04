package id.mfahmifauzy.tuntas.domain.usecase;

import id.mfahmifauzy.tuntas.core.common.AppError;
import id.mfahmifauzy.tuntas.data.repository.SessionRepository;

public class RestoreSessionUseCase {
    private final SessionRepository repository;

    public RestoreSessionUseCase(SessionRepository repository) {
        this.repository = repository;
    }

    public boolean hasSession() {
        return repository.hasLocalSession();
    }

    public SessionRepository.SessionSnapshot execute() throws AppError {
        return repository.refreshSession();
    }
}
