package id.mfahmifauzy.formyjob.core.update;

import java.io.File;

public interface ApkDownloader {
    void download(
            String downloadUrl,
            String expectedFilePath,
            File destination,
            long expectedSize,
            DownloadProgressListener listener
    ) throws UpdateDownloadException;
}
