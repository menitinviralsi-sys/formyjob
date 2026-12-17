package id.mfahmifauzy.formyjob.core.update;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;

public final class InstallerProtectionRegistry {
    public interface Clock {
        long currentTimeMillis();
    }

    public enum ReadStatus {
        MISSING,
        VALID,
        CORRUPT,
        UNREADABLE
    }

    public enum Reason {
        CORRUPT,
        UNREADABLE,
        INVALID_FILE,
        PACKAGE_MISMATCH,
        TOO_MANY_PENDING,
        WRITE_FAILED
    }

    public static final String REGISTRY_FILE_NAME = "installer-protection.json";
    public static final String DEFAULT_REGISTRY_DIRECTORY = "update-installer-protection";
    public static final int SCHEMA_VERSION = 1;
    public static final int MAX_PENDING_INSTALLER_APKS = 3;
    public static final String STATUS_PENDING_INSTALLER = "PENDING_INSTALLER";

    private static final int MAX_REGISTRY_BYTES = 256 * 1024;
    private static final Pattern MANAGED_APK_NAME = Pattern.compile(
            "^formyjob-update-\\d+-[A-Za-z0-9_-]+\\.apk$"
    );
    private static final String KEY_SCHEMA_VERSION = "schema_version";
    private static final String KEY_ENTRIES = "entries";
    private static final String KEY_FILE_NAME = "file_name";
    private static final String KEY_PACKAGE_NAME = "package_name";
    private static final String KEY_VERSION_CODE = "version_code";
    private static final String KEY_LAUNCHED_AT = "launched_at_millis";
    private static final String KEY_STATUS = "status";

    private static final String MESSAGE_CORRUPT =
            "Data perlindungan berkas pembaruan rusak atau tidak dapat diverifikasi. "
                    + "Pembersihan dan pembaruan baru dihentikan untuk keamanan.";
    private static final String MESSAGE_UNREADABLE =
            "Data perlindungan berkas pembaruan tidak dapat dibaca. "
                    + "Pembersihan dan pembaruan baru dihentikan untuk keamanan.";
    private static final String MESSAGE_TOO_MANY =
            "Terlalu banyak berkas pembaruan yang menunggu instalasi. "
                    + "Selesaikan atau batalkan pembaruan sebelumnya sebelum mencoba lagi.";
    private static final String MESSAGE_WRITE_FAILED =
            "Data perlindungan berkas pembaruan gagal disimpan. "
                    + "Pemasang Android tidak dibuka.";
    private static final String MESSAGE_INVALID_FILE =
            "Berkas pembaruan tidak valid untuk dilindungi.";
    private static final String MESSAGE_PACKAGE_MISMATCH =
            "Package ID pembaruan tidak sesuai.";

    public static final class Entry {
        public final String fileName;
        public final String packageName;
        public final int versionCode;
        public final long launchedAtMillis;
        public final String status;

        Entry(
                String fileName,
                String packageName,
                int versionCode,
                long launchedAtMillis,
                String status
        ) {
            this.fileName = fileName;
            this.packageName = packageName;
            this.versionCode = versionCode;
            this.launchedAtMillis = launchedAtMillis;
            this.status = status;
        }
    }

    public static final class RegistryException extends Exception {
        private final Reason reason;

        public RegistryException(Reason reason, String message) {
            super(message);
            this.reason = reason;
        }

        public RegistryException(Reason reason, String message, Throwable cause) {
            super(message, cause);
            this.reason = reason;
        }

        public Reason getReason() {
            return reason;
        }
    }

    public static final class ReadResult {
        private final ReadStatus status;
        private final List<Entry> entries;

        private ReadResult(ReadStatus status, List<Entry> entries) {
            this.status = status;
            this.entries = Collections.unmodifiableList(new ArrayList<>(entries));
        }

        public ReadStatus getStatus() {
            return status;
        }

        public boolean isTrusted() {
            return status == ReadStatus.MISSING || status == ReadStatus.VALID;
        }

        public List<Entry> getEntries() {
            return entries;
        }
    }

    public static final class StartupResult {
        private final boolean cleanupAllowed;
        private final List<Entry> pendingEntries;

        private StartupResult(boolean cleanupAllowed, List<Entry> pendingEntries) {
            this.cleanupAllowed = cleanupAllowed;
            this.pendingEntries = Collections.unmodifiableList(
                    new ArrayList<>(pendingEntries)
            );
        }

        static StartupResult blocked() {
            return new StartupResult(false, Collections.emptyList());
        }

        static StartupResult allowed(List<Entry> pendingEntries) {
            return new StartupResult(true, pendingEntries);
        }

        public boolean isCleanupAllowed() {
            return cleanupAllowed;
        }

        public List<Entry> getPendingEntries() {
            return pendingEntries;
        }
    }

    private final File updatesDirectory;
    private final File registryFile;
    private final Clock clock;
    private final Object lock = new Object();

    public InstallerProtectionRegistry(File updatesDirectory) {
        this(updatesDirectory, defaultRegistryFile(updatesDirectory), System::currentTimeMillis);
    }

    public InstallerProtectionRegistry(
            File updatesDirectory,
            File registryFile,
            Clock clock
    ) {
        if (updatesDirectory == null || registryFile == null || clock == null) {
            throw new IllegalArgumentException("Konfigurasi registry pembaruan tidak valid.");
        }
        this.updatesDirectory = updatesDirectory;
        this.registryFile = registryFile.getAbsoluteFile();
        this.clock = clock;
    }

    private static File defaultRegistryFile(File updatesDirectory) {
        if (updatesDirectory == null) {
            throw new IllegalArgumentException("Direktori pembaruan tidak valid.");
        }
        File absoluteUpdates = updatesDirectory.getAbsoluteFile();
        File parent = absoluteUpdates.getParentFile();
        File base = parent == null ? absoluteUpdates : parent;
        return new File(
                new File(base, DEFAULT_REGISTRY_DIRECTORY),
                REGISTRY_FILE_NAME
        );
    }

    public File getRegistryFile() {
        return registryFile;
    }

    public Object getLock() {
        return lock;
    }

    public ReadResult read() {
        synchronized (lock) {
            return readLocked();
        }
    }

    public StartupResult reconcileOnStartup(Integer installedVersionCode) {
        synchronized (lock) {
            ReadResult current = readLocked();
            if (!current.isTrusted()) {
                return StartupResult.blocked();
            }
            List<Entry> persisted = current.entries;
            if (installedVersionCode == null || installedVersionCode <= 0) {
                return StartupResult.allowed(persisted);
            }
            List<Entry> remaining = new ArrayList<>();
            boolean changed = false;
            for (Entry entry : persisted) {
                if (installedVersionCode >= entry.versionCode) {
                    changed = true;
                } else {
                    remaining.add(entry);
                }
            }
            if (!changed) {
                return StartupResult.allowed(persisted);
            }
            try {
                writeEntriesLocked(remaining);
                return StartupResult.allowed(remaining);
            } catch (RegistryException exception) {
                return StartupResult.allowed(persisted);
            }
        }
    }

    public void ensureCanCreateNewDownload() throws RegistryException {
        synchronized (lock) {
            ReadResult current = readLocked();
            if (!current.isTrusted()) {
                throw untrustedException(current.getStatus());
            }
            if (current.entries.size() >= MAX_PENDING_INSTALLER_APKS) {
                throw new RegistryException(Reason.TOO_MANY_PENDING, MESSAGE_TOO_MANY);
            }
        }
    }

    public void persistInstallerProtection(
            File apkFile,
            String packageName,
            int versionCode
    ) throws RegistryException {
        if (apkFile == null || !apkFile.isFile() || !apkFile.canRead()) {
            throw new RegistryException(Reason.INVALID_FILE, MESSAGE_INVALID_FILE);
        }
        if (!UpdateConstants.APP_PACKAGE_NAME.equals(packageName)) {
            throw new RegistryException(Reason.PACKAGE_MISMATCH, MESSAGE_PACKAGE_MISMATCH);
        }
        if (versionCode < 1) {
            throw new RegistryException(Reason.INVALID_FILE, MESSAGE_INVALID_FILE);
        }
        String fileName = validatedManagedFileName(apkFile);
        synchronized (lock) {
            ReadResult current = readLocked();
            if (!current.isTrusted()) {
                throw untrustedException(current.getStatus());
            }
            List<Entry> updated = new ArrayList<>();
            boolean replaced = false;
            for (Entry entry : current.entries) {
                if (fileName.equals(entry.fileName)) {
                    replaced = true;
                } else {
                    updated.add(entry);
                }
            }
            if (!replaced && updated.size() >= MAX_PENDING_INSTALLER_APKS) {
                throw new RegistryException(Reason.TOO_MANY_PENDING, MESSAGE_TOO_MANY);
            }
            long now;
            try {
                now = clock.currentTimeMillis();
            } catch (RuntimeException exception) {
                throw new RegistryException(
                        Reason.WRITE_FAILED,
                        MESSAGE_WRITE_FAILED,
                        exception
                );
            }
            if (now < 0) {
                now = 0L;
            }
            updated.add(new Entry(
                    fileName,
                    UpdateConstants.APP_PACKAGE_NAME,
                    versionCode,
                    now,
                    STATUS_PENDING_INSTALLER
            ));
            writeEntriesLocked(updated);
        }
    }

    File resolveEntryFile(Entry entry) {
        return new File(updatesDirectory, entry.fileName);
    }

    private RegistryException untrustedException(ReadStatus status) {
        if (status == ReadStatus.UNREADABLE) {
            return new RegistryException(Reason.UNREADABLE, MESSAGE_UNREADABLE);
        }
        return new RegistryException(Reason.CORRUPT, MESSAGE_CORRUPT);
    }

    private String validatedManagedFileName(File apkFile) throws RegistryException {
        String name = apkFile.getName();
        if (!isValidManagedApkName(name) || !isCanonicalFileInsideUpdates(apkFile, name)) {
            throw new RegistryException(Reason.INVALID_FILE, MESSAGE_INVALID_FILE);
        }
        return name;
    }

    private boolean isCanonicalFileInsideUpdates(File file, String expectedName) {
        try {
            File base = updatesDirectory.getCanonicalFile();
            File canonical = file.getCanonicalFile();
            File expected = new File(base, expectedName).getCanonicalFile();
            return canonical.equals(expected)
                    && canonical.getParentFile() != null
                    && canonical.getParentFile().equals(base);
        } catch (IOException exception) {
            return false;
        }
    }

    private static boolean isValidManagedApkName(String fileName) {
        return fileName != null
                && !fileName.contains("/")
                && !fileName.contains("\\")
                && MANAGED_APK_NAME.matcher(fileName).matches();
    }

    private ReadResult readLocked() {
        if (!registryFile.exists()) {
            return new ReadResult(ReadStatus.MISSING, Collections.emptyList());
        }
        if (!registryFile.isFile() || !registryFile.canRead()) {
            return new ReadResult(ReadStatus.UNREADABLE, Collections.emptyList());
        }
        long length = registryFile.length();
        if (length <= 0 || length > MAX_REGISTRY_BYTES) {
            return new ReadResult(ReadStatus.CORRUPT, Collections.emptyList());
        }
        String content;
        try {
            content = new String(readBytesBounded(registryFile), StandardCharsets.UTF_8);
        } catch (IOException exception) {
            return new ReadResult(ReadStatus.UNREADABLE, Collections.emptyList());
        }
        return parseRegistry(content);
    }

    private ReadResult parseRegistry(String content) {
        JsonElement rootElement;
        try {
            rootElement = JsonParser.parseString(content);
        } catch (JsonParseException | IllegalStateException exception) {
            return corruptResult();
        }
        if (rootElement == null || !rootElement.isJsonObject()) {
            return corruptResult();
        }
        JsonObject root = rootElement.getAsJsonObject();
        Integer schemaVersion = getInt(root, KEY_SCHEMA_VERSION);
        if (schemaVersion == null || schemaVersion != SCHEMA_VERSION) {
            return corruptResult();
        }
        JsonElement entriesElement = root.get(KEY_ENTRIES);
        if (entriesElement == null || !entriesElement.isJsonArray()) {
            return corruptResult();
        }
        JsonArray entriesArray = entriesElement.getAsJsonArray();
        List<Entry> entries = new ArrayList<>();
        Set<String> fileNames = new HashSet<>();
        for (JsonElement entryElement : entriesArray) {
            Entry entry = parseEntry(entryElement);
            if (entry == null || !fileNames.add(entry.fileName)) {
                return corruptResult();
            }
            entries.add(entry);
        }
        return new ReadResult(ReadStatus.VALID, entries);
    }

    private Entry parseEntry(JsonElement entryElement) {
        if (entryElement == null || !entryElement.isJsonObject()) {
            return null;
        }
        JsonObject object = entryElement.getAsJsonObject();
        String fileName = getString(object, KEY_FILE_NAME);
        String packageName = getString(object, KEY_PACKAGE_NAME);
        Integer versionCode = getInt(object, KEY_VERSION_CODE);
        Long launchedAtMillis = getLong(object, KEY_LAUNCHED_AT);
        String status = getString(object, KEY_STATUS);
        if (fileName == null
                || packageName == null
                || versionCode == null
                || launchedAtMillis == null
                || status == null) {
            return null;
        }
        if (!isValidManagedApkName(fileName)
                || !isCanonicalFileInsideUpdates(new File(updatesDirectory, fileName), fileName)) {
            return null;
        }
        if (!UpdateConstants.APP_PACKAGE_NAME.equals(packageName)) {
            return null;
        }
        if (versionCode < 1
                || launchedAtMillis < 0
                || !STATUS_PENDING_INSTALLER.equals(status)) {
            return null;
        }
        return new Entry(
                fileName,
                packageName,
                versionCode,
                launchedAtMillis,
                status
        );
    }

    private static ReadResult corruptResult() {
        return new ReadResult(ReadStatus.CORRUPT, Collections.emptyList());
    }

    private static byte[] readBytesBounded(File file) throws IOException {
        try (FileInputStream input = new FileInputStream(file);
             ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[4096];
            int total = 0;
            int read;
            while ((read = input.read(buffer)) != -1) {
                total += read;
                if (total > MAX_REGISTRY_BYTES) {
                    throw new IOException("Registry terlalu besar.");
                }
                output.write(buffer, 0, read);
            }
            return output.toByteArray();
        }
    }

    private void writeEntriesLocked(List<Entry> entries) throws RegistryException {
        try {
            byte[] payload = serializeEntries(entries).getBytes(StandardCharsets.UTF_8);
            File parent = registryFile.getParentFile();
            if (parent == null) {
                throw new IOException("Direktori registry tidak tersedia.");
            }
            if (!parent.exists() && !parent.mkdirs()) {
                throw new IOException("Direktori registry gagal dibuat.");
            }
            if (!parent.isDirectory()) {
                throw new IOException("Direktori registry tidak valid.");
            }
            if (registryFile.exists() && !registryFile.isFile()) {
                throw new IOException("Registry bukan berkas.");
            }
            File temporary = null;
            try {
                temporary = File.createTempFile("installer-protection-", ".tmp", parent);
                try (FileOutputStream stream = new FileOutputStream(temporary, false)) {
                    stream.write(payload);
                    stream.flush();
                    stream.getFD().sync();
                }
                if (!temporary.renameTo(registryFile)
                        && !replaceRegistryFallback(temporary)) {
                    throw new IOException("Registry gagal dipindahkan.");
                }
                temporary = null;
            } finally {
                if (temporary != null && temporary.exists()) {
                    temporary.delete();
                }
            }
        } catch (IOException exception) {
            throw new RegistryException(
                    Reason.WRITE_FAILED,
                    MESSAGE_WRITE_FAILED,
                    exception
            );
        }
    }

    private boolean replaceRegistryFallback(File temporary) {
        if (!registryFile.exists() || !registryFile.isFile()) {
            return false;
        }
        File backup = new File(
                registryFile.getParentFile(),
                registryFile.getName() + ".replacing"
        );
        if (backup.exists() && !backup.delete()) {
            return false;
        }
        if (!registryFile.renameTo(backup)) {
            return false;
        }
        if (temporary.renameTo(registryFile)) {
            backup.delete();
            return true;
        }
        backup.renameTo(registryFile);
        return false;
    }

    private static String serializeEntries(List<Entry> entries) {
        JsonObject root = new JsonObject();
        root.addProperty(KEY_SCHEMA_VERSION, SCHEMA_VERSION);
        JsonArray array = new JsonArray();
        for (Entry entry : entries) {
            JsonObject object = new JsonObject();
            object.addProperty(KEY_FILE_NAME, entry.fileName);
            object.addProperty(KEY_PACKAGE_NAME, entry.packageName);
            object.addProperty(KEY_VERSION_CODE, entry.versionCode);
            object.addProperty(KEY_LAUNCHED_AT, entry.launchedAtMillis);
            object.addProperty(KEY_STATUS, entry.status);
            array.add(object);
        }
        root.add(KEY_ENTRIES, array);
        return root.toString();
    }

    private static String getString(JsonObject object, String key) {
        JsonElement element = object.get(key);
        if (element == null
                || !element.isJsonPrimitive()
                || !element.getAsJsonPrimitive().isString()) {
            return null;
        }
        return element.getAsString();
    }

    private static Integer getInt(JsonObject object, String key) {
        Long value = getLong(object, key);
        if (value == null || value < Integer.MIN_VALUE || value > Integer.MAX_VALUE) {
            return null;
        }
        return value.intValue();
    }

    private static Long getLong(JsonObject object, String key) {
        JsonElement element = object.get(key);
        if (element == null
                || !element.isJsonPrimitive()
                || !element.getAsJsonPrimitive().isNumber()) {
            return null;
        }
        String raw = element.getAsString();
        if (!raw.matches("-?\\d+")) {
            return null;
        }
        try {
            return Long.parseLong(raw);
        } catch (NumberFormatException exception) {
            return null;
        }
    }
}
