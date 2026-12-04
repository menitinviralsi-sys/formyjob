package id.mfahmifauzy.tuntas;

import android.content.Context;
import android.content.Intent;

import androidx.test.core.app.ApplicationProvider;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.rules.ActivityScenarioRule;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Rule;
import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.tuntas.feature.matter.MatterDetailActivity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

@RunWith(AndroidJUnit4.class)
public class MatterUiInstrumentedTest {
    @Rule
    public ActivityScenarioRule<MainActivity> mainScenarioRule =
            new ActivityScenarioRule<>(MainActivity.class);

    @Test
    public void mainActivityLaunchesAndContextIsValid() {
        Context context = ApplicationProvider.getApplicationContext();
        assertEquals("id.mfahmifauzy.tuntas", context.getPackageName());
        assertNotNull(mainScenarioRule.getScenario());
    }

    @Test
    public void matterDetailActivityClassIsInPackage() {
        assertEquals(
                "id.mfahmifauzy.tuntas.feature.matter.MatterDetailActivity",
                MatterDetailActivity.class.getName()
        );
    }
}
