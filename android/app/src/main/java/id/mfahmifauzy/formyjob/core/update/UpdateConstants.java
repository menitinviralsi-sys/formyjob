package id.mfahmifauzy.formyjob.core.update;

public final class UpdateConstants {
    public static final String APP_PACKAGE_NAME = "id.mfahmifauzy.formyjob";
    public static final String ALLOWED_DOWNLOAD_HOST = "apokbsbrjbefdzbhimtu.supabase.co";
    public static final String RELEASE_BUCKET_PATH_PREFIX =
            "/storage/v1/object/public/android-releases/";
    public static final String RELEASE_BUCKET_NAME = "android-releases";
    public static final String APK_MIME_TYPE =
            "application/vnd.android.package-archive";
    public static final String UPDATE_FILES_DIRECTORY = "updates";
    public static final String UPDATE_FILE_PREFIX = "formyjob-update-";
    public static final long MAX_FILE_SIZE_BYTES = 1_073_741_824L;
    public static final String EXPECTED_PLATFORM = "android";

    private UpdateConstants() {}
}
