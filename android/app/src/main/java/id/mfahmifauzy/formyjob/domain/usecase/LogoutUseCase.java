package id.mfahmifauzy.formyjob.domain.usecase;

import id.mfahmifauzy.formyjob.data.repository.SessionRepository;

public class LogoutUseCase {
    private final SessionRepository repository;

    public LogoutUseCase(SessionRepository repository) {
        this.repository = repository;
    }

    public SessionRepository.LogoutResult execute() {
        return repository.logout();
    }
}
