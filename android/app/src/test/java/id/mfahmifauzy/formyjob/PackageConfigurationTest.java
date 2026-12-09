package id.mfahmifauzy.formyjob;

import org.junit.Test;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class PackageConfigurationTest {
    @Test
    public void applicationPackageIsConfigured() {
        assertEquals("id.mfahmifauzy.formyjob", BuildConfig.APPLICATION_ID);
    }

    @Test
    public void foundationConfigurationIsPresent() {
        assertFalse(BuildConfig.VERSION_NAME.isEmpty());
    }

    @Test
    public void debugApiUrlTargetsConfiguredNetworkHost() {
        URI apiUri = URI.create(BuildConfig.API_BASE_URL);
        assertTrue(apiUri.isAbsolute());
        assertTrue(apiUri.getHost() != null && !apiUri.getHost().isEmpty());
        assertTrue(
                "http".equalsIgnoreCase(apiUri.getScheme())
                        || "https".equalsIgnoreCase(apiUri.getScheme())
        );
        String host = apiUri.getHost().toLowerCase(Locale.ROOT);
        assertFalse("localhost".equals(host));
        assertFalse("127.0.0.1".equals(host));
        assertFalse("10.0.2.2".equals(host));
    }

    @Test
    public void debugNetworkConfigAllowsLocalLanWhileReleaseRemainsRestricted() throws Exception {
        String debugConfig = Files.readString(
                Path.of("src/debug/res/xml/network_security_config.xml"),
                StandardCharsets.UTF_8
        );
        String releaseConfig = Files.readString(
                Path.of("src/main/res/xml/network_security_config.xml"),
                StandardCharsets.UTF_8
        );
        assertTrue(debugConfig.contains("cleartextTrafficPermitted=\"true\""));
        assertTrue(releaseConfig.contains("cleartextTrafficPermitted=\"false\""));
    }
}
