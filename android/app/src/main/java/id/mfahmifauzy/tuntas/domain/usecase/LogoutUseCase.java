package id.mfahmifauzy.tuntas.domain.usecase;

import id.mfahmifauzy.tuntas.data.repository.SessionRepository;

public class LogoutUseCase {
    private final SessionRepository repository;

    public LogoutUseCase(SessionRepository repository) {
        this.repository = repository;
    }

    public SessionRepository.LogoutResult execute() {
        return repository.logout();
    }
}
