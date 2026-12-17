package id.mfahmifauzy.formyjob;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;

import id.mfahmifauzy.formyjob.data.remote.dto.AndroidReleaseDto;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

final class AppUpdateTestFixtures {
    static final String FILE_PATH = "releases/1.0.2/FormyJob.apk";
    static final String DOWNLOAD_URL =
            "https://apokbsbrjbefdzbhimtu.supabase.co"
                    + "/storage/v1/object/public/android-releases/"
                    + FILE_PATH;
    static final String SAMPLE_SHA256 =
            "0123456789abcdef0123456789abcdef"
                    + "0123456789abcdef0123456789abcdef";

    private AppUpdateTestFixtures() {}

    static AndroidReleaseDto validDto() {
        AndroidReleaseDto dto = new AndroidReleaseDto();
        dto.platform = "android";
        dto.version_code = 3;
        dto.version_name = "1.0.2";
        dto.file_path = FILE_PATH;
        dto.file_size = 1024L;
        dto.sha256 = SAMPLE_SHA256;
        dto.min_sdk = 24;
        dto.minimum_supported_version_code = null;
        dto.release_notes = "Perbaikan stabilitas dan peningkatan keamanan.";
        dto.published_at = "2026-12-16T09:30:00Z";
        dto.download_url = DOWNLOAD_URL;
        return dto;
    }

    static AndroidRelease releaseWithContent(File contentFile) throws IOException {
        byte[] bytes = Files.readAllBytes(contentFile.toPath());
        String sha = id.mfahmifauzy.formyjob.core.update.FileIntegrityVerifier
                .sha256Hex(contentFile);
        return new AndroidRelease(
                "android",
                3,
                "1.0.2",
                FILE_PATH,
                bytes.length,
                sha,
                24,
                null,
                "Perbaikan stabilitas.",
                "2026-12-16T09:30:00Z",
                DOWNLOAD_URL
        );
    }

    static File writeTempFile(File directory, String name, byte[] content)
            throws IOException {
        File file = new File(directory, name);
        Files.write(file.toPath(), content);
        return file;
    }

    static byte[] utf8(String content) {
        return content.getBytes(StandardCharsets.UTF_8);
    }
}
