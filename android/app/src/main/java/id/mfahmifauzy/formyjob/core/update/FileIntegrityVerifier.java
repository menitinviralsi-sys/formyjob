package id.mfahmifauzy.formyjob.core.update;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Locale;

public final class FileIntegrityVerifier {
    public enum Reason {
        FILE_UNREADABLE,
        SIZE_MISMATCH,
        CHECKSUM_MISMATCH
    }

    public static final class VerificationException extends Exception {
        private final Reason reason;

        public VerificationException(Reason reason, String message) {
            super(message);
            this.reason = reason;
        }

        public Reason getReason() {
            return reason;
        }
    }

    private FileIntegrityVerifier() {}

    public static void verifySizeAndSha256(
            File file,
            long expectedSize,
            String expectedSha256
    ) throws VerificationException {
        if (file == null || !file.isFile() || !file.canRead() || expectedSize < 1) {
            throw new VerificationException(
                    Reason.FILE_UNREADABLE,
                    "File pembaruan tidak dapat dibaca."
            );
        }
        if (expectedSha256 == null || expectedSha256.isEmpty()) {
            throw new VerificationException(
                    Reason.CHECKSUM_MISMATCH,
                    "Checksum pembaruan tidak tersedia."
            );
        }
        if (file.length() != expectedSize) {
            throw new VerificationException(
                    Reason.SIZE_MISMATCH,
                    "Ukuran file pembaruan tidak sesuai."
            );
        }
        String actualHash;
        try {
            actualHash = sha256Hex(file);
        } catch (IOException exception) {
            throw new VerificationException(
                    Reason.FILE_UNREADABLE,
                    "File pembaruan tidak dapat dibaca."
            );
        }
        if (!actualHash.equals(expectedSha256.toLowerCase(Locale.ROOT))) {
            throw new VerificationException(
                    Reason.CHECKSUM_MISMATCH,
                    "Checksum file pembaruan tidak cocok."
            );
        }
    }

    public static String sha256Hex(File file) throws IOException {
        MessageDigest digest;
        try {
            digest = MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException exception) {
            throw new IOException("SHA-256 tidak tersedia.");
        }
        byte[] buffer = new byte[8192];
        try (InputStream input = new FileInputStream(file)) {
            int read;
            while ((read = input.read(buffer)) != -1) {
                digest.update(buffer, 0, read);
            }
        }
        return toHex(digest.digest());
    }

    private static String toHex(byte[] bytes) {
        StringBuilder builder = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) {
            builder.append(Character.forDigit((value >> 4) & 0x0F, 16));
            builder.append(Character.forDigit(value & 0x0F, 16));
        }
        return builder.toString();
    }
}
