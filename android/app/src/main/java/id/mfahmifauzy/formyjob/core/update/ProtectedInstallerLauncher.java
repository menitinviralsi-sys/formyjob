package id.mfahmifauzy.formyjob.core.update;

import java.io.File;

public final class ProtectedInstallerLauncher {
    public interface PlatformLauncher {
        void launch(File apkFile);
    }

    private final InstallerProtectionRegistry registry;

    public ProtectedInstallerLauncher(InstallerProtectionRegistry registry) {
        if (registry == null) {
            throw new IllegalArgumentException("Registry perlindungan pembaruan tidak valid.");
        }
        this.registry = registry;
    }

    public void launch(
            File apkFile,
            String packageName,
            int apkVersionCode,
            PlatformLauncher platformLauncher
    ) throws InstallerProtectionRegistry.RegistryException {
        if (platformLauncher == null) {
            throw new IllegalArgumentException("Pemanggil pemasang tidak valid.");
        }
        registry.persistInstallerProtection(apkFile, packageName, apkVersionCode);
        platformLauncher.launch(apkFile);
    }
}
