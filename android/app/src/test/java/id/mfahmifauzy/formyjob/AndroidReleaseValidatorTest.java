package id.mfahmifauzy.formyjob;

import org.junit.Test;

import id.mfahmifauzy.formyjob.core.update.AndroidReleaseValidator;
import id.mfahmifauzy.formyjob.core.update.InvalidUpdateMetadataException;
import id.mfahmifauzy.formyjob.data.remote.dto.AndroidReleaseDto;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertThrows;

public class AndroidReleaseValidatorTest {
    @Test
    public void validMetadataMapsAllFields() throws Exception {
        AndroidReleaseDto dto = AppUpdateTestFixtures.validDto();
        AndroidRelease release = AndroidReleaseValidator.validate(dto);

        assertEquals("android", release.platform);
        assertEquals(3, release.versionCode);
        assertEquals("1.0.2", release.versionName);
        assertEquals(AppUpdateTestFixtures.FILE_PATH, release.filePath);
        assertEquals(1024L, release.fileSize);
        assertEquals(AppUpdateTestFixtures.SAMPLE_SHA256, release.sha256);
        assertEquals(24, release.minSdk);
        assertNull(release.minimumSupportedVersionCode);
        assertEquals(dto.release_notes, release.releaseNotes);
        assertEquals(dto.published_at, release.publishedAt);
        assertEquals(AppUpdateTestFixtures.DOWNLOAD_URL, release.downloadUrl);
    }

    @Test
    public void nullMinimumSupportedVersionCodeIsAccepted() throws Exception {
        AndroidReleaseDto dto = AppUpdateTestFixtures.validDto();
        dto.minimum_supported_version_code = null;
        AndroidRelease release = AndroidReleaseValidator.validate(dto);
        assertNull(release.minimumSupportedVersionCode);
    }

    @Test
    public void minimumSupportedVersionCodeWithinRangeIsAccepted() throws Exception {
        AndroidReleaseDto dto = AppUpdateTestFixtures.validDto();
        dto.minimum_supported_version_code = 2;
        AndroidRelease release = AndroidReleaseValidator.validate(dto);
        assertEquals(Integer.valueOf(2), release.minimumSupportedVersionCode);
    }

    @Test
    public void minimumSupportedVersionCodeAboveReleaseVersionIsRejected() {
        AndroidReleaseDto dto = AppUpdateTestFixtures.validDto();
        dto.minimum_supported_version_code = 4;
        assertInvalid(dto);
    }

    @Test
    public void incompleteMetadataIsRejected() {
        AndroidReleaseDto missingPlatform = AppUpdateTestFixtures.validDto();
        missingPlatform.platform = null;
        assertInvalid(missingPlatform);

        AndroidReleaseDto missingVersionCode = AppUpdateTestFixtures.validDto();
        missingVersionCode.version_code = null;
        assertInvalid(missingVersionCode);

        AndroidReleaseDto missingVersionName = AppUpdateTestFixtures.validDto();
        missingVersionName.version_name = null;
        assertInvalid(missingVersionName);

        AndroidReleaseDto missingFilePath = AppUpdateTestFixtures.validDto();
        missingFilePath.file_path = null;
        assertInvalid(missingFilePath);

        AndroidReleaseDto missingFileSize = AppUpdateTestFixtures.validDto();
        missingFileSize.file_size = null;
        assertInvalid(missingFileSize);

        AndroidReleaseDto missingSha = AppUpdateTestFixtures.validDto();
        missingSha.sha256 = null;
        assertInvalid(missingSha);

        AndroidReleaseDto missingMinSdk = AppUpdateTestFixtures.validDto();
        missingMinSdk.min_sdk = null;
        assertInvalid(missingMinSdk);

        AndroidReleaseDto missingPublished = AppUpdateTestFixtures.validDto();
        missingPublished.published_at = null;
        assertInvalid(missingPublished);

        AndroidReleaseDto missingDownloadUrl = AppUpdateTestFixtures.validDto();
        missingDownloadUrl.download_url = null;
        assertInvalid(missingDownloadUrl);
    }

    @Test
    public void invalidFieldValuesAreRejected() {
        AndroidReleaseDto wrongPlatform = AppUpdateTestFixtures.validDto();
        wrongPlatform.platform = "ios";
        assertInvalid(wrongPlatform);

        AndroidReleaseDto zeroVersion = AppUpdateTestFixtures.validDto();
        zeroVersion.version_code = 0;
        assertInvalid(zeroVersion);

        AndroidReleaseDto blankName = AppUpdateTestFixtures.validDto();
        blankName.version_name = " 1.0.2 ";
        assertInvalid(blankName);

        AndroidReleaseDto badSha = AppUpdateTestFixtures.validDto();
        badSha.sha256 = "ABCDEF";
        assertInvalid(badSha);

        AndroidReleaseDto zeroSize = AppUpdateTestFixtures.validDto();
        zeroSize.file_size = 0L;
        assertInvalid(zeroSize);

        AndroidReleaseDto badMinSdk = AppUpdateTestFixtures.validDto();
        badMinSdk.min_sdk = 0;
        assertInvalid(badMinSdk);

        AndroidReleaseDto badPublished = AppUpdateTestFixtures.validDto();
        badPublished.published_at = "2026-12-16 09:30:00";
        assertInvalid(badPublished);

        AndroidReleaseDto httpsOnly = AppUpdateTestFixtures.validDto();
        httpsOnly.download_url = httpsOnly.download_url.replace("https://", "http://");
        assertInvalid(httpsOnly);

        AndroidReleaseDto hostMismatch = AppUpdateTestFixtures.validDto();
        hostMismatch.download_url = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                "apokbsbrjbefdzbhimtu.supabase.co",
                "evil.example.com"
        );
        assertInvalid(hostMismatch);

        AndroidReleaseDto pathMismatch = AppUpdateTestFixtures.validDto();
        pathMismatch.download_url = AppUpdateTestFixtures.DOWNLOAD_URL.replace(
                "FormyJob.apk",
                "Other.apk"
        );
        assertInvalid(pathMismatch);
    }

    private static void assertInvalid(AndroidReleaseDto dto) {
        assertThrows(
                InvalidUpdateMetadataException.class,
                () -> AndroidReleaseValidator.validate(dto)
        );
    }
}
