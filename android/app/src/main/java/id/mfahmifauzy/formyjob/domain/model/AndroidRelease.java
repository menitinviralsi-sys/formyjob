package id.mfahmifauzy.formyjob.domain.model;

public final class AndroidRelease {
    public final String platform;
    public final int versionCode;
    public final String versionName;
    public final String filePath;
    public final long fileSize;
    public final String sha256;
    public final int minSdk;
    public final Integer minimumSupportedVersionCode;
    public final String releaseNotes;
    public final String publishedAt;
    public final String downloadUrl;

    public AndroidRelease(
            String platform,
            int versionCode,
            String versionName,
            String filePath,
            long fileSize,
            String sha256,
            int minSdk,
            Integer minimumSupportedVersionCode,
            String releaseNotes,
            String publishedAt,
            String downloadUrl
    ) {
        this.platform = platform;
        this.versionCode = versionCode;
        this.versionName = versionName;
        this.filePath = filePath;
        this.fileSize = fileSize;
        this.sha256 = sha256;
        this.minSdk = minSdk;
        this.minimumSupportedVersionCode = minimumSupportedVersionCode;
        this.releaseNotes = releaseNotes;
        this.publishedAt = publishedAt;
        this.downloadUrl = downloadUrl;
    }
}
