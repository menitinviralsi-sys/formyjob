package id.mfahmifauzy.formyjob.core.update;

import java.net.URI;
import java.net.URISyntaxException;
import java.util.Locale;
import java.util.regex.Pattern;

public final class ReleaseDownloadUrlValidator {
    private static final Pattern RELEASE_FILE_PATH_PATTERN = Pattern.compile(
            "^releases/[A-Za-z0-9][A-Za-z0-9._-]{0,63}/"
                    + "[A-Za-z0-9][A-Za-z0-9._-]{0,120}\\.apk$"
    );

    private ReleaseDownloadUrlValidator() {}

    public static URI validate(String downloadUrl, String expectedFilePath)
            throws InvalidDownloadUrlException {
        if (downloadUrl == null || expectedFilePath == null) {
            throw new InvalidDownloadUrlException("URL unduhan tidak valid.");
        }
        if (downloadUrl.isEmpty() || downloadUrl.length() > 2048) {
            throw new InvalidDownloadUrlException("URL unduhan tidak valid.");
        }
        if (!downloadUrl.equals(downloadUrl.trim()) || containsWhitespace(downloadUrl)) {
            throw new InvalidDownloadUrlException("URL unduhan tidak valid.");
        }
        if (downloadUrl.indexOf('\\') >= 0
                || downloadUrl.indexOf('?') >= 0
                || downloadUrl.indexOf('#') >= 0) {
            throw new InvalidDownloadUrlException("URL unduhan tidak valid.");
        }
        validateReleaseFilePath(expectedFilePath);

        URI uri;
        try {
            uri = new URI(downloadUrl);
        } catch (URISyntaxException exception) {
            throw new InvalidDownloadUrlException("URL unduhan tidak valid.");
        }
        if (!uri.isAbsolute() || uri.isOpaque()) {
            throw new InvalidDownloadUrlException("URL unduhan tidak valid.");
        }
        if (uri.getScheme() == null
                || !"https".equals(uri.getScheme().toLowerCase(Locale.ROOT))) {
            throw new InvalidDownloadUrlException("URL unduhan harus menggunakan HTTPS.");
        }
        if (uri.getRawUserInfo() != null || uri.getHost() == null) {
            throw new InvalidDownloadUrlException("Host URL unduhan tidak diizinkan.");
        }
        String host = uri.getHost().toLowerCase(Locale.ROOT);
        if (!UpdateConstants.ALLOWED_DOWNLOAD_HOST.equals(host)) {
            throw new InvalidDownloadUrlException("Host URL unduhan tidak diizinkan.");
        }
        if (uri.getPort() != -1 && uri.getPort() != 443) {
            throw new InvalidDownloadUrlException("Port URL unduhan tidak diizinkan.");
        }
        if (uri.getRawQuery() != null || uri.getRawFragment() != null) {
            throw new InvalidDownloadUrlException("URL unduhan tidak boleh memiliki query atau fragment.");
        }
        String rawPath = uri.getRawPath();
        if (rawPath == null
                || rawPath.indexOf('%') >= 0
                || rawPath.indexOf('\\') >= 0
                || !rawPath.startsWith(UpdateConstants.RELEASE_BUCKET_PATH_PREFIX)) {
            throw new InvalidDownloadUrlException("Path URL unduhan tidak diizinkan.");
        }
        String pathSuffix = rawPath.substring(UpdateConstants.RELEASE_BUCKET_PATH_PREFIX.length());
        validateReleaseFilePath(pathSuffix);
        if (!pathSuffix.equals(expectedFilePath)) {
            throw new InvalidDownloadUrlException("Path URL unduhan tidak sesuai metadata.");
        }
        return uri;
    }

    public static URI resolveRedirect(URI currentUri, String location, String expectedFilePath)
            throws InvalidDownloadUrlException {
        if (currentUri == null || location == null || location.trim().isEmpty()) {
            throw new InvalidDownloadUrlException("Redirect unduhan tidak valid.");
        }
        if (containsWhitespace(location) || location.indexOf('\\') >= 0) {
            throw new InvalidDownloadUrlException("Redirect unduhan tidak valid.");
        }
        URI resolved;
        try {
            resolved = currentUri.resolve(location);
        } catch (IllegalArgumentException exception) {
            throw new InvalidDownloadUrlException("Redirect unduhan tidak valid.");
        }
        return validate(resolved.toString(), expectedFilePath);
    }

    private static void validateReleaseFilePath(String filePath)
            throws InvalidDownloadUrlException {
        if (filePath.isEmpty()
                || filePath.length() > 256
                || filePath.indexOf('%') >= 0
                || filePath.indexOf('\\') >= 0
                || !RELEASE_FILE_PATH_PATTERN.matcher(filePath).matches()) {
            throw new InvalidDownloadUrlException("Struktur path rilis tidak diizinkan.");
        }
        for (String segment : filePath.split("/")) {
            if (".".equals(segment) || "..".equals(segment) || segment.isEmpty()) {
                throw new InvalidDownloadUrlException("Struktur path rilis tidak diizinkan.");
            }
        }
    }

    private static boolean containsWhitespace(String value) {
        for (int index = 0; index < value.length(); index++) {
            if (Character.isWhitespace(value.charAt(index))) {
                return true;
            }
        }
        return false;
    }
}
