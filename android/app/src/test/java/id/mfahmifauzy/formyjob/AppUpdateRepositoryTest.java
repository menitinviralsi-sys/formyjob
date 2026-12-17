package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;
import java.util.concurrent.TimeUnit;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.repository.AppUpdateRepository;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;
import okhttp3.OkHttpClient;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import okhttp3.mockwebserver.SocketPolicy;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class AppUpdateRepositoryTest {
    private MockWebServer server;
    private AppUpdateRepository repository;

    @Before
    public void setUp() throws IOException {
        server = new MockWebServer();
        server.start();
        repository = new AppUpdateRepository(apiWithClient(new OkHttpClient()));
    }

    @After
    public void tearDown() throws IOException {
        server.shutdown();
    }

    @Test
    public void latestReleaseEndpointIsParsedAndAllFieldsAreMapped() throws Exception {
        server.enqueue(jsonResponse(200, validJson()));

        AndroidRelease release = repository.fetchLatestAndroidRelease();

        assertEquals("android", release.platform);
        assertEquals(3, release.versionCode);
        assertEquals("1.0.2", release.versionName);
        assertEquals(AppUpdateTestFixtures.FILE_PATH, release.filePath);
        assertEquals(1024L, release.fileSize);
        assertEquals(AppUpdateTestFixtures.SAMPLE_SHA256, release.sha256);
        assertEquals(24, release.minSdk);
        assertNull(release.minimumSupportedVersionCode);
        assertEquals(
                "Perbaikan stabilitas dan peningkatan keamanan.",
                release.releaseNotes
        );
        assertEquals("2026-12-16T09:30:00Z", release.publishedAt);
        assertEquals(AppUpdateTestFixtures.DOWNLOAD_URL, release.downloadUrl);
        assertEquals(
                "/api/v1/app-releases/android/latest",
                server.takeRequest().getPath()
        );
    }

    @Test
    public void serverErrorIsMappedWithoutCrash() {
        server.enqueue(jsonResponse(500, "{\"detail\":\"internal\"}"));

        AppError error = assertThrows(
                AppError.class,
                () -> repository.fetchLatestAndroidRelease()
        );
        assertEquals(AppError.Kind.SERVER, error.getKind());
        assertTrue(error.getMessage().contains("tidak tersedia"));
    }

    @Test
    public void notFoundIsMappedWithoutCrash() {
        server.enqueue(jsonResponse(404, "{\"detail\":\"not found\"}"));

        AppError error = assertThrows(
                AppError.class,
                () -> repository.fetchLatestAndroidRelease()
        );
        assertEquals(AppError.Kind.VALIDATION, error.getKind());
    }

    @Test
    public void invalidJsonIsMappedWithoutCrash() {
        server.enqueue(jsonResponse(200, "{not-valid-json"));

        AppError error = assertThrows(
                AppError.class,
                () -> repository.fetchLatestAndroidRelease()
        );
        assertTrue(error instanceof AppError);
        assertTrue(error.getMessage() != null && !error.getMessage().contains("{not"));
    }

    @Test
    public void incompleteMetadataIsMappedWithoutCrash() {
        String missingDownloadUrl = validJson().replace(
                ",\"download_url\":\"" + AppUpdateTestFixtures.DOWNLOAD_URL + "\"",
                ""
        );
        server.enqueue(jsonResponse(200, missingDownloadUrl));

        AppError error = assertThrows(
                AppError.class,
                () -> repository.fetchLatestAndroidRelease()
        );
        assertEquals(AppError.Kind.VALIDATION, error.getKind());
    }

    @Test
    public void offlineNetworkFailureIsMappedWithoutCrash() {
        server.enqueue(new MockResponse()
                .setSocketPolicy(SocketPolicy.DISCONNECT_AT_START));

        AppError error = assertThrows(
                AppError.class,
                () -> repository.fetchLatestAndroidRelease()
        );
        assertEquals(AppError.Kind.NETWORK, error.getKind());
    }

    @Test
    public void timeoutIsMappedWithoutCrash() {
        AppUpdateRepository shortTimeoutRepository = new AppUpdateRepository(
                apiWithClient(new OkHttpClient.Builder()
                        .connectTimeout(100, TimeUnit.MILLISECONDS)
                        .readTimeout(100, TimeUnit.MILLISECONDS)
                        .build())
        );
        server.enqueue(jsonResponse(200, validJson())
                .setBodyDelay(500, TimeUnit.MILLISECONDS));

        AppError error = assertThrows(
                AppError.class,
                () -> shortTimeoutRepository.fetchLatestAndroidRelease()
        );
        assertEquals(AppError.Kind.TIMEOUT, error.getKind());
    }

    private TuntasApi apiWithClient(OkHttpClient client) {
        Retrofit retrofit = new Retrofit.Builder()
                .baseUrl(server.url("/api/v1/"))
                .client(client)
                .addConverterFactory(GsonConverterFactory.create(new Gson()))
                .build();
        return retrofit.create(TuntasApi.class);
    }

    private static MockResponse jsonResponse(int code, String body) {
        return new MockResponse()
                .setResponseCode(code)
                .setBody(body)
                .addHeader("Content-Type", "application/json");
    }

    private static String validJson() {
        return "{"
                + "\"platform\":\"android\","
                + "\"version_code\":3,"
                + "\"version_name\":\"1.0.2\","
                + "\"file_path\":\"" + AppUpdateTestFixtures.FILE_PATH + "\","
                + "\"file_size\":1024,"
                + "\"sha256\":\"" + AppUpdateTestFixtures.SAMPLE_SHA256 + "\","
                + "\"min_sdk\":24,"
                + "\"minimum_supported_version_code\":null,"
                + "\"release_notes\":\"Perbaikan stabilitas dan peningkatan keamanan.\","
                + "\"published_at\":\"2026-12-16T09:30:00Z\","
                + "\"download_url\":\"" + AppUpdateTestFixtures.DOWNLOAD_URL + "\""
                + "}";
    }
}
