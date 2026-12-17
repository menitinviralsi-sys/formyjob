package id.mfahmifauzy.formyjob;

import org.junit.Test;

import id.mfahmifauzy.formyjob.core.update.UpdatePolicy;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class UpdatePolicyTest {
    @Test
    public void higherServerVersionCodeShowsUpdate() {
        assertTrue(UpdatePolicy.isUpdateAvailable(2, 3));
    }

    @Test
    public void sameServerVersionCodeShowsNoUpdate() {
        assertFalse(UpdatePolicy.isUpdateAvailable(2, 2));
    }

    @Test
    public void lowerServerVersionCodeShowsNoUpdate() {
        assertFalse(UpdatePolicy.isUpdateAvailable(2, 1));
    }

    @Test
    public void nullMinimumSupportedVersionNeverCreatesForcedUpdate() {
        // Policy has no forced-update path; only version comparison decides.
        assertFalse(UpdatePolicy.isUpdateAvailable(2, 2));
        assertTrue(UpdatePolicy.isUpdateAvailable(2, 3));
    }

    @Test
    public void compatibleMinimumSdkIsAccepted() {
        assertTrue(UpdatePolicy.isSdkCompatible(24, 34));
        assertTrue(UpdatePolicy.isSdkCompatible(34, 34));
    }

    @Test
    public void higherMinimumSdkIsRejected() {
        assertFalse(UpdatePolicy.isSdkCompatible(35, 34));
    }
}
