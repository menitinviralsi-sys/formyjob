package id.mfahmifauzy.formyjob.core.common;

public class AppError extends Exception {
    public enum Kind {
        CONFIGURATION,
        NETWORK,
        TIMEOUT,
        UNAUTHORIZED,
        VALIDATION,
        CONFLICT,
        SERVER,
        UNKNOWN
    }

    private final Kind kind;

    public AppError(Kind kind, String message) {
        super(message);
        this.kind = kind;
    }

    public Kind getKind() {
        return kind;
    }
}
