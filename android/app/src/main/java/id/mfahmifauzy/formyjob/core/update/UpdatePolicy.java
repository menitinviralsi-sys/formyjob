package id.mfahmifauzy.formyjob.core.update;

public final class UpdatePolicy {
    private UpdatePolicy() {}

    public static boolean isUpdateAvailable(int installedVersionCode, int releaseVersionCode) {
        return releaseVersionCode > installedVersionCode;
    }

    public static boolean isSdkCompatible(int minimumSdk, int deviceSdkInt) {
        return minimumSdk <= deviceSdkInt;
    }
}
