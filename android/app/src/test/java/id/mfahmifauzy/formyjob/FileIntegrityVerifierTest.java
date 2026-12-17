package id.mfahmifauzy.formyjob;

import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.nio.file.Files;

import id.mfahmifauzy.formyjob.core.update.FileIntegrityVerifier;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertThrows;

public class FileIntegrityVerifierTest {
    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    @Test
    public void matchingSizeAndHashPass() throws Exception {
        File file = temporaryFolder.newFile("match.bin");
        byte[] content = AppUpdateTestFixtures.utf8("formyjob-apk-content");
        Files.write(file.toPath(), content);
        String hash = FileIntegrityVerifier.sha256Hex(file);
        assertEquals(64, hash.length());

        FileIntegrityVerifier.verifySizeAndSha256(file, content.length, hash);
    }

    @Test
    public void mismatchingHashIsRejected() throws Exception {
        File file = temporaryFolder.newFile("bad-hash.bin");
        byte[] content = AppUpdateTestFixtures.utf8("formyjob-apk-content");
        Files.write(file.toPath(), content);

        FileIntegrityVerifier.VerificationException exception = assertThrows(
                FileIntegrityVerifier.VerificationException.class,
                () -> FileIntegrityVerifier.verifySizeAndSha256(
                        file,
                        content.length,
                        AppUpdateTestFixtures.SAMPLE_SHA256
                )
        );
        assertEquals(
                FileIntegrityVerifier.Reason.CHECKSUM_MISMATCH,
                exception.getReason()
        );
    }

    @Test
    public void mismatchingSizeIsRejected() throws Exception {
        File file = temporaryFolder.newFile("bad-size.bin");
        byte[] content = AppUpdateTestFixtures.utf8("formyjob-apk-content");
        Files.write(file.toPath(), content);
        String hash = FileIntegrityVerifier.sha256Hex(file);

        FileIntegrityVerifier.VerificationException exception = assertThrows(
                FileIntegrityVerifier.VerificationException.class,
                () -> FileIntegrityVerifier.verifySizeAndSha256(
                        file,
                        content.length + 1L,
                        hash
                )
        );
        assertEquals(FileIntegrityVerifier.Reason.SIZE_MISMATCH, exception.getReason());
    }

    @Test
    public void missingFileIsUnreadable() {
        File missing = new File(temporaryFolder.getRoot(), "missing.bin");
        FileIntegrityVerifier.VerificationException exception = assertThrows(
                FileIntegrityVerifier.VerificationException.class,
                () -> FileIntegrityVerifier.verifySizeAndSha256(
                        missing,
                        10L,
                        AppUpdateTestFixtures.SAMPLE_SHA256
                )
        );
        assertEquals(FileIntegrityVerifier.Reason.FILE_UNREADABLE, exception.getReason());
    }
}
