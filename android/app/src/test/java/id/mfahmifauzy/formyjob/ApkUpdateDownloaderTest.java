package id.mfahmifauzy.formyjob;

import org.junit.After;
import org.junit.Before;
import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.net.URI;
import java.nio.file.Files;
import java.util.concurrent.atomic.AtomicInteger;

import id.mfahmifauzy.formyjob.core.update.ApkUpdateDownloader;
import id.mfahmifauzy.formyjob.core.update.DownloadProgressListener;
import id.mfahmifauzy.formyjob.core.update.InvalidDownloadUrlException;
import id.mfahmifauzy.formyjob.core.update.UpdateDownloadException;
import okhttp3.OkHttpClient;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import okhttp3.mockwebserver.SocketPolicy;
import okio.Buffer;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class ApkUpdateDownloaderTest {
    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    private MockWebServer server;
    private String baseUrl;
    private String downloadUrl;
    private ApkUpdateDownloader downloader;
    private File destination;

    @Before
    public void setUp() throws Exception {
        server = new MockWebServer();
        server.start();
        baseUrl = server.url("/").toString();
        downloadUrl = server.url(
                "/storage/v1/object/public/android-releases/"
                        + AppUpdateTestFixtures.FILE_PATH
        ).toString();
        downloader = new ApkUpdateDownloader(
                new OkHttpClient(),
                (url, expectedFilePath) -> {
                    if (!url.startsWith(baseUrl)) {
                        throw new InvalidDownloadUrlException("host ditolak");
                    }
                    return URI.create(url);
                }
        );
        destination = new File(temporaryFolder.getRoot(), "download.part");
    }

    @After
    public void tearDown() throws Exception {
        server.shutdown();
    }

    @Test
    public void successfulDownloadStreamsBytesAndReportsProgress() throws Exception {
        byte[] payload = AppUpdateTestFixtures.utf8("apk-download-payload");
        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody(new Buffer().write(payload)));
        AtomicInteger progressEvents = new AtomicInteger();

        downloader.download(
                downloadUrl,
                AppUpdateTestFixtures.FILE_PATH,
                destination,
                payload.length,
                progressListener(progressEvents)
        );

        assertTrue(destination.isFile());
        assertArrayEquals(payload, Files.readAllBytes(destination.toPath()));
        assertTrue(progressEvents.get() > 0);
        assertEquals(
                "/storage/v1/object/public/android-releases/"
                        + AppUpdateTestFixtures.FILE_PATH,
                server.takeRequest().getPath()
        );
    }

    @Test
    public void httpErrorFailsAndDeletesDestination() {
        server.enqueue(new MockResponse().setResponseCode(500));

        assertThrows(
                UpdateDownloadException.class,
                () -> downloader.download(
                        downloadUrl,
                        AppUpdateTestFixtures.FILE_PATH,
                        destination,
                        10L,
                        null
                )
        );
        assertFalse(destination.exists());
    }

    @Test
    public void networkFailureDoesNotCrashAndDeletesDestination() {
        server.enqueue(new MockResponse()
                .setSocketPolicy(SocketPolicy.DISCONNECT_AT_START));

        assertThrows(
                UpdateDownloadException.class,
                () -> downloader.download(
                        downloadUrl,
                        AppUpdateTestFixtures.FILE_PATH,
                        destination,
                        10L,
                        null
                )
        );
        assertFalse(destination.exists());
    }

    @Test
    public void redirectToOtherHostIsRejectedWithoutFollowing() throws Exception {
        server.enqueue(new MockResponse()
                .setResponseCode(302)
                .addHeader(
                        "Location",
                        "https://evil.example.com/storage/v1/object/public/"
                                + "android-releases/releases/1.0.2/FormyJob.apk"
                ));

        assertThrows(
                UpdateDownloadException.class,
                () -> downloader.download(
                        downloadUrl,
                        AppUpdateTestFixtures.FILE_PATH,
                        destination,
                        10L,
                        null
                )
        );
        assertEquals(1, server.getRequestCount());
        assertFalse(destination.exists());
    }

    @Test
    public void allowedRelativeRedirectIsFollowed() throws Exception {
        byte[] payload = AppUpdateTestFixtures.utf8("redirected-apk");
        String allowedPath = "/storage/v1/object/public/android-releases/"
                + AppUpdateTestFixtures.FILE_PATH;
        server.enqueue(new MockResponse()
                .setResponseCode(302)
                .addHeader("Location", allowedPath));
        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody(new Buffer().write(payload)));

        downloader.download(
                downloadUrl,
                AppUpdateTestFixtures.FILE_PATH,
                destination,
                payload.length,
                null
        );

        assertEquals(2, server.getRequestCount());
        assertArrayEquals(payload, Files.readAllBytes(destination.toPath()));
    }

    @Test
    public void mismatchingBodySizeFailsAndDeletesDestination() {
        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody(new Buffer().write(AppUpdateTestFixtures.utf8("short"))));

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> downloader.download(
                        downloadUrl,
                        AppUpdateTestFixtures.FILE_PATH,
                        destination,
                        100L,
                        null
                )
        );
        assertTrue(exception.getMessage().toLowerCase().contains("ukuran"));
        assertFalse(destination.exists());
    }

    @Test
    public void totalCallTimeoutFailsAndDeletesDestination() {
        server.enqueue(new MockResponse()
                .setSocketPolicy(SocketPolicy.NO_RESPONSE));
        ApkUpdateDownloader shortTimeoutDownloader = new ApkUpdateDownloader(
                new OkHttpClient(),
                (url, expectedFilePath) -> {
                    if (!url.startsWith(baseUrl)) {
                        throw new InvalidDownloadUrlException("host ditolak");
                    }
                    return URI.create(url);
                },
                400L
        );

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> shortTimeoutDownloader.download(
                        downloadUrl,
                        AppUpdateTestFixtures.FILE_PATH,
                        destination,
                        10L,
                        null
                )
        );
        assertTrue(exception.getMessage().toLowerCase().contains("waktu"));
        assertFalse(destination.exists());
    }

    private static DownloadProgressListener progressListener(AtomicInteger events) {
        return new DownloadProgressListener() {
            @Override
            public void onProgress(long bytesDownloaded, long totalBytes) {
                events.incrementAndGet();
            }

            @Override
            public void onVerifying() {
            }
        };
    }
}
