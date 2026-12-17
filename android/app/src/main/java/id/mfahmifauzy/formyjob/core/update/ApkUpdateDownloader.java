package id.mfahmifauzy.formyjob.core.update;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InterruptedIOException;
import java.io.OutputStream;
import java.net.URI;
import java.util.concurrent.TimeUnit;

import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.Response;
import okhttp3.ResponseBody;

public final class ApkUpdateDownloader implements ApkDownloader {
    public interface UrlValidator {
        URI validate(String url, String expectedFilePath) throws InvalidDownloadUrlException;
    }

    public static final long DEFAULT_TOTAL_TIMEOUT_MILLIS = TimeUnit.MINUTES.toMillis(10);

    private static final int MAX_REDIRECTS = 3;
    private static final int BUFFER_SIZE = 8192;

    private final OkHttpClient client;
    private final UrlValidator urlValidator;
    private final long totalTimeoutMillis;

    public ApkUpdateDownloader(OkHttpClient baseClient) {
        this(baseClient, ReleaseDownloadUrlValidator::validate);
    }

    public ApkUpdateDownloader(OkHttpClient baseClient, UrlValidator urlValidator) {
        this(baseClient, urlValidator, DEFAULT_TOTAL_TIMEOUT_MILLIS);
    }

    public ApkUpdateDownloader(
            OkHttpClient baseClient,
            UrlValidator urlValidator,
            long totalTimeoutMillis
    ) {
        if (baseClient == null || urlValidator == null || totalTimeoutMillis <= 0) {
            throw new IllegalArgumentException("Klien unduhan tidak valid.");
        }
        this.totalTimeoutMillis = totalTimeoutMillis;
        this.client = baseClient.newBuilder()
                .connectTimeout(15, TimeUnit.SECONDS)
                .readTimeout(60, TimeUnit.SECONDS)
                .writeTimeout(30, TimeUnit.SECONDS)
                .callTimeout(totalTimeoutMillis, TimeUnit.MILLISECONDS)
                .followRedirects(false)
                .followSslRedirects(false)
                .build();
        this.urlValidator = urlValidator;
    }

    @Override
    public void download(
            String downloadUrl,
            String expectedFilePath,
            File destination,
            long expectedSize,
            DownloadProgressListener listener
    ) throws UpdateDownloadException {
        deleteQuietly(destination);
        if (destination == null || destination.getParentFile() == null
                || !destination.getParentFile().isDirectory()) {
            throw new UpdateDownloadException("Penyimpanan pembaruan tidak tersedia.");
        }
        if (expectedSize < 1) {
            throw new UpdateDownloadException("Ukuran pembaruan tidak valid.");
        }

        URI currentUri;
        try {
            currentUri = urlValidator.validate(downloadUrl, expectedFilePath);
        } catch (InvalidDownloadUrlException exception) {
            throw new UpdateDownloadException(
                    "Alamat unduhan pembaruan tidak valid."
            );
        }
        long deadlineNanos = System.nanoTime()
                + TimeUnit.MILLISECONDS.toNanos(totalTimeoutMillis);

        for (int redirectCount = 0; redirectCount <= MAX_REDIRECTS; redirectCount++) {
            long remainingMillis = remainingTimeoutMillis(deadlineNanos);
            if (remainingMillis <= 0) {
                deleteQuietly(destination);
                throw new UpdateDownloadException(
                        "Waktu unduh pembaruan habis. Silakan coba lagi."
                );
            }
            Request request = new Request.Builder()
                    .url(currentUri.toString())
                    .get()
                    .build();
            Response response = null;
            try {
                OkHttpClient requestClient = client;
                if (remainingMillis < totalTimeoutMillis) {
                    requestClient = client.newBuilder()
                            .callTimeout(remainingMillis, TimeUnit.MILLISECONDS)
                            .build();
                }
                response = requestClient.newCall(request).execute();
                int code = response.code();
                if (isRedirect(code)) {
                    String location = response.header("Location");
                    if (location == null || redirectCount == MAX_REDIRECTS) {
                        throw new UpdateDownloadException(
                                "Pengalihan unduhan pembaruan tidak valid."
                        );
                    }
                    try {
                        URI resolved = currentUri.resolve(location);
                        currentUri = urlValidator.validate(
                                resolved.toString(),
                                expectedFilePath
                        );
                    } catch (IllegalArgumentException | InvalidDownloadUrlException exception) {
                        throw new UpdateDownloadException(
                                "Pengalihan unduhan pembaruan tidak diizinkan."
                        );
                    }
                    continue;
                }
                if (!response.isSuccessful()) {
                    throw new UpdateDownloadException(
                            "Unduhan pembaruan tidak tersedia saat ini."
                    );
                }
                ResponseBody body = response.body();
                if (body == null) {
                    throw new UpdateDownloadException(
                            "Unduhan pembaruan tidak tersedia saat ini."
                    );
                }
                writeBodyToFile(body, destination, expectedSize, listener);
                return;
            } catch (IOException exception) {
                deleteQuietly(destination);
                if (isTimeout(exception)) {
                    throw new UpdateDownloadException(
                            "Waktu unduh pembaruan habis. Silakan coba lagi.",
                            exception
                    );
                }
                throw new UpdateDownloadException(
                        "Unduhan pembaruan gagal. Periksa koneksi internet Anda.",
                        exception
                );
            } catch (UpdateDownloadException exception) {
                deleteQuietly(destination);
                throw exception;
            } catch (RuntimeException exception) {
                deleteQuietly(destination);
                throw new UpdateDownloadException(
                        "Unduhan pembaruan gagal diproses.",
                        exception
                );
            } finally {
                if (response != null) {
                    response.close();
                }
            }
        }
        deleteQuietly(destination);
        throw new UpdateDownloadException("Pengalihan unduhan pembaruan terlalu banyak.");
    }

    private long remainingTimeoutMillis(long deadlineNanos) {
        long remainingNanos = deadlineNanos - System.nanoTime();
        if (remainingNanos <= 0) {
            return 0;
        }
        long remainingMillis = TimeUnit.NANOSECONDS.toMillis(remainingNanos);
        return remainingMillis > 0 ? remainingMillis : 1;
    }

    private void writeBodyToFile(
            ResponseBody body,
            File destination,
            long expectedSize,
            DownloadProgressListener listener
    ) throws IOException, UpdateDownloadException {
        byte[] buffer = new byte[BUFFER_SIZE];
        long totalRead = 0L;
        int lastPercent = -1;
        try (InputStream input = body.byteStream();
             OutputStream output = new FileOutputStream(destination, false)) {
            int read;
            while ((read = input.read(buffer)) != -1) {
                totalRead += read;
                if (totalRead > expectedSize) {
                    throw new UpdateDownloadException("Ukuran file pembaruan tidak sesuai.");
                }
                output.write(buffer, 0, read);
                if (listener != null) {
                    int percent = (int) Math.min(100L, (totalRead * 100L) / expectedSize);
                    if (percent != lastPercent) {
                        lastPercent = percent;
                        notifyProgress(listener, totalRead, expectedSize);
                    }
                }
            }
            output.flush();
        }
        if (totalRead != expectedSize) {
            throw new UpdateDownloadException("Ukuran file pembaruan tidak sesuai.");
        }
    }

    private void notifyProgress(
            DownloadProgressListener listener,
            long bytesDownloaded,
            long totalBytes
    ) {
        try {
            listener.onProgress(bytesDownloaded, totalBytes);
        } catch (RuntimeException ignored) {
        }
    }

    private static boolean isRedirect(int code) {
        return code == 301 || code == 302 || code == 303
                || code == 307 || code == 308;
    }

    private static boolean isTimeout(Throwable throwable) {
        Throwable current = throwable;
        while (current != null) {
            if (current instanceof InterruptedIOException
                    || current instanceof java.net.SocketTimeoutException) {
                return true;
            }
            String message = current.getMessage();
            if (message != null && message.toLowerCase(java.util.Locale.ROOT)
                    .contains("timeout")) {
                return true;
            }
            current = current.getCause();
        }
        return false;
    }

    private static void deleteQuietly(File file) {
        if (file != null && file.isFile() && file.exists()) {
            file.delete();
        }
    }
}
