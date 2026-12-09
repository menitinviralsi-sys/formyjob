package id.mfahmifauzy.formyjob.domain.usecase;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.data.repository.SessionRepository;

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
