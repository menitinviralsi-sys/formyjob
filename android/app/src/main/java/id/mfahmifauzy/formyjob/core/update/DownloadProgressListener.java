package id.mfahmifauzy.formyjob.core.update;

public interface DownloadProgressListener {
    void onProgress(long bytesDownloaded, long totalBytes);

    void onVerifying();
}
