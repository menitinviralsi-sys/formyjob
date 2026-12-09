package id.mfahmifauzy.formyjob.data.local.entity;

public final class SyncOutboxStatus {
    public static final String PENDING = "PENDING";
    public static final String PROCESSING = "PROCESSING";
    public static final String RETRY = "RETRY";
    public static final String SYNCED = "SYNCED";
    public static final String CONFLICT = "CONFLICT";
    public static final String FAILED = "FAILED";
    public static final String BLOCKED_AUTH = "BLOCKED_AUTH";

    private SyncOutboxStatus() {
    }

    public static boolean isValid(String status) {
        return PENDING.equals(status)
                || PROCESSING.equals(status)
                || RETRY.equals(status)
                || SYNCED.equals(status)
                || CONFLICT.equals(status)
                || FAILED.equals(status)
                || BLOCKED_AUTH.equals(status);
    }
}
