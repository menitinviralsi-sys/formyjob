package id.mfahmifauzy.formyjob;

import org.junit.Test;

import java.net.URI;

import id.mfahmifauzy.formyjob.core.update.InvalidDownloadUrlException;
import id.mfahmifauzy.formyjob.core.update.ReleaseDownloadUrlValidator;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertThrows;

public class ReleaseDownloadUrlValidatorTest {
    @Test
    public void allowedSupabaseUrlIsAccepted() throws Exception {
        URI uri = ReleaseDownloadUrlValidator.validate(
                AppUpdateTestFixtures.DOWNLOAD_URL,
                AppUpdateTestFixtures.FILE_PATH
        );
        assertEquals("apokbsbrjbefdzbhimtu.supabase.co", uri.getHost());
        assertEquals("https", uri.getScheme());
    }

    @Test
    public void httpUrlIsRejected() {
        String httpUrl = AppUpdateTestFixtures.DOWNLOAD_URL.replace("https://", "http://");
        assertThrows(
                InvalidDownloadUrlException.class,
                () -> ReleaseDownloadUrlValidator.validate(
                        httpUrl,
                        AppUpdateTestFixtures.FILE_PATH
                )
        );
    }

    @Test
    public void disallowedHostIsRejected() {
        String[] hosts = {
                "evil.example.com",
                "apokbsbrjbefdzbhimtu.supabase.co.evil.example.com",
                "evil.apokbsbrjbefdzbhimtu.supabase.co"
        };
        for (String host : hosts) {
            String url = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                    "apokbsbrjbefdzbhimtu.supabase.co",
                    host
            );
            assertThrows(
                    InvalidDownloadUrlException.class,
                    () -> ReleaseDownloadUrlValidator.validate(
                            url,
                            AppUpdateTestFixtures.FILE_PATH
                    )
            );
        }
    }

    @Test
    public void userInfoAndNonDefaultPortAreRejected() {
        String userInfoUrl = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                "https://",
                "https://user:pass@"
        );
        assertThrows(
                InvalidDownloadUrlException.class,
                () -> ReleaseDownloadUrlValidator.validate(
                        userInfoUrl,
                        AppUpdateTestFixtures.FILE_PATH
                )
        );

        String portUrl = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                ".supabase.co/",
                ".supabase.co:8443/"
        );
        assertThrows(
                InvalidDownloadUrlException.class,
                () -> ReleaseDownloadUrlValidator.validate(
                        portUrl,
                        AppUpdateTestFixtures.FILE_PATH
                )
        );
    }

    @Test
    public void wrongBucketAndUnsafePathAreRejected() {
        String wrongBucket = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                "android-releases",
                "other-bucket"
        );
        assertThrows(
                InvalidDownloadUrlException.class,
                () -> ReleaseDownloadUrlValidator.validate(
                        wrongBucket,
                        AppUpdateTestFixtures.FILE_PATH
                )
        );

        String[] badFilePaths = {
                "releases/1.0.2/../secret.apk",
                "releases/1.0.2/%2e%2e.apk",
                "releases/1.0.2/FormyJob.txt",
                "releases/1.0.2/sub/FormyJob.apk",
                "releases/1.0.2\\FormyJob.apk"
        };
        for (String badPath : badFilePaths) {
            String url = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                    AppUpdateTestFixtures.FILE_PATH,
                    badPath
            );
            assertThrows(
                    InvalidDownloadUrlException.class,
                    () -> ReleaseDownloadUrlValidator.validate(url, badPath)
            );
        }
    }

    @Test
    public void queryFragmentBackslashAndWhitespaceAreRejected() {
        String[] badUrls = {
                AppUpdateTestFixtures.DOWNLOAD_URL + "?token=abc",
                AppUpdateTestFixtures.DOWNLOAD_URL + "#fragment",
                AppUpdateTestFixtures.DOWNLOAD_URL.replace("/releases/", "\\releases\\"),
                AppUpdateTestFixtures.DOWNLOAD_URL + " "
        };
        for (String url : badUrls) {
            assertThrows(
                    InvalidDownloadUrlException.class,
                    () -> ReleaseDownloadUrlValidator.validate(
                            url,
                            AppUpdateTestFixtures.FILE_PATH
                    )
            );
        }
    }

    @Test
    public void redirectToOtherHostOrHttpIsRejected() throws Exception {
        URI current = URI.create(AppUpdateTestFixtures.DOWNLOAD_URL);
        assertThrows(
                InvalidDownloadUrlException.class,
                () -> ReleaseDownloadUrlValidator.resolveRedirect(
                        current,
                        "https://evil.example.com/storage/v1/object/public/"
                                + "android-releases/releases/1.0.2/FormyJob.apk",
                        AppUpdateTestFixtures.FILE_PATH
                )
        );
        assertThrows(
                InvalidDownloadUrlException.class,
                () -> ReleaseDownloadUrlValidator.resolveRedirect(
                        current,
                        AppUpdateTestFixtures.DOWNLOAD_URL.replace("https://", "http://"),
                        AppUpdateTestFixtures.FILE_PATH
                )
        );
        String relativeAllowed = "/storage/v1/object/public/android-releases/"
                + AppUpdateTestFixtures.FILE_PATH;
        URI resolved = ReleaseDownloadUrlValidator.resolveRedirect(
                current,
                relativeAllowed,
                AppUpdateTestFixtures.FILE_PATH
        );
        assertEquals(AppUpdateTestFixtures.DOWNLOAD_URL, resolved.toString());
    }
}
