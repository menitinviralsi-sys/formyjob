package id.mfahmifauzy.formyjob;

import android.content.Context;

import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.formyjob.feature.auth.RegistrationActivity;
import id.mfahmifauzy.formyjob.feature.personnel.PersonnelManagementActivity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

@RunWith(AndroidJUnit4.class)
public class RegistrationPersonnelUiInstrumentedTest {
    @Test
    public void registrationActivityIsInExpectedPackage() {
        Context context =
                ApplicationProvider.getApplicationContext();
        assertEquals(
                "id.mfahmifauzy.formyjob",
                context.getPackageName()
        );
        assertNotNull(RegistrationActivity.class);
    }

    @Test
    public void personnelActivityIsInExpectedPackage() {
        Context context =
                ApplicationProvider.getApplicationContext();
        assertEquals(
                "id.mfahmifauzy.formyjob",
                context.getPackageName()
        );
        assertNotNull(PersonnelManagementActivity.class);
    }
}
