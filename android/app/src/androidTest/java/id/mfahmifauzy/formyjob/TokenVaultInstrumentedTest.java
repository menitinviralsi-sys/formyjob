package id.mfahmifauzy.formyjob;

import android.content.Context;
import android.content.ContextWrapper;
import android.content.SharedPreferences;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.formyjob.core.security.TokenVault;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

@RunWith(AndroidJUnit4.class)
public class TokenVaultInstrumentedTest {
    private TokenVault vault;

    @Before
    public void setUp() {
        Context context = new ContextWrapper(
                InstrumentationRegistry.getInstrumentation().getTargetContext()
        ) {
            @Override
            public SharedPreferences getSharedPreferences(String name, int mode) {
                return getBaseContext().getSharedPreferences(
                        name + "_instrumented_test",
                        mode
                );
            }
        };
        vault = new TokenVault(context);
        vault.clear();
    }

    @Test
    public void saveReplaceAndClearTokens() {
        assertTrue(vault.hasEncryptedStorage());
        assertFalse(vault.hasSession());

        vault.saveTokens("access-one", "refresh-one");
        assertEquals("access-one", vault.getAccessToken());
        assertEquals("refresh-one", vault.getRefreshToken());
        assertTrue(vault.hasSession());

        vault.saveTokens("access-two", "refresh-two");
        assertEquals("access-two", vault.getAccessToken());
        assertEquals("refresh-two", vault.getRefreshToken());

        vault.saveAccessTokenOnly("access-only");
        assertEquals("access-only", vault.getAccessToken());
        assertNull(vault.getRefreshToken());

        vault.clear();
        assertFalse(vault.hasSession());
        assertNull(vault.getAccessToken());
        assertNull(vault.getRefreshToken());
    }
}
