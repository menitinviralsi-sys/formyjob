package id.mfahmifauzy.formyjob.core.update;

import java.util.regex.Pattern;

import id.mfahmifauzy.formyjob.data.remote.dto.AndroidReleaseDto;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

public final class AndroidReleaseValidator {
    private static final Pattern SHA256_PATTERN = Pattern.compile("^[0-9a-f]{64}$");
    private static final Pattern PUBLISHED_AT_PATTERN = Pattern.compile(
            "^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}(?:\\.\\d+)?(?:Z|[+-]\\d{2}:\\d{2})$"
    );

    private AndroidReleaseValidator() {}

    public static AndroidRelease validate(AndroidReleaseDto dto)
            throws InvalidUpdateMetadataException {
        if (dto == null) {
            throw invalid("Metadata pembaruan tidak tersedia.");
        }
        if (!UpdateConstants.EXPECTED_PLATFORM.equals(dto.platform)) {
            throw invalid("Platform metadata tidak valid.");
        }
        if (dto.version_code == null || dto.version_code < 1) {
            throw invalid("Version code tidak valid.");
        }
        if (dto.version_name == null
                || dto.version_name.isEmpty()
                || dto.version_name.length() > 64
                || !dto.version_name.equals(dto.version_name.trim())) {
            throw invalid("Nama versi tidak valid.");
        }
        if (dto.file_size == null
                || dto.file_size < 1
                || dto.file_size > UpdateConstants.MAX_FILE_SIZE_BYTES) {
            throw invalid("Ukuran file tidak valid.");
        }
        if (dto.sha256 == null || !SHA256_PATTERN.matcher(dto.sha256).matches()) {
            throw invalid("Checksum metadata tidak valid.");
        }
        if (dto.min_sdk == null || dto.min_sdk < 1 || dto.min_sdk > 100) {
            throw invalid("Min SDK tidak valid.");
        }
        if (dto.minimum_supported_version_code != null
                && (dto.minimum_supported_version_code < 1
                || dto.minimum_supported_version_code > dto.version_code)) {
            throw invalid("Minimum supported version code tidak valid.");
        }
        if (dto.release_notes != null && dto.release_notes.length() > 5000) {
            throw invalid("Catatan rilis terlalu panjang.");
        }
        if (dto.published_at == null
                || !PUBLISHED_AT_PATTERN.matcher(dto.published_at).matches()) {
            throw invalid("Waktu publikasi tidak valid.");
        }
        if (dto.download_url == null || dto.download_url.length() > 2048) {
            throw invalid("URL unduhan tidak valid.");
        }
        try {
            ReleaseDownloadUrlValidator.validate(dto.download_url, dto.file_path);
        } catch (InvalidDownloadUrlException exception) {
            throw invalid("URL unduhan tidak valid.");
        }
        return new AndroidRelease(
                dto.platform,
                dto.version_code,
                dto.version_name,
                dto.file_path,
                dto.file_size,
                dto.sha256,
                dto.min_sdk,
                dto.minimum_supported_version_code,
                dto.release_notes,
                dto.published_at,
                dto.download_url
        );
    }

    private static InvalidUpdateMetadataException invalid(String message) {
        return new InvalidUpdateMetadataException(message);
    }
}
