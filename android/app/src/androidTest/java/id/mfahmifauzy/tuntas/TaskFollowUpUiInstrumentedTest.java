package id.mfahmifauzy.tuntas;

import android.content.Context;

import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.tuntas.feature.followup.FollowUpCreateActivity;
import id.mfahmifauzy.tuntas.feature.followup.FollowUpDetailActivity;
import id.mfahmifauzy.tuntas.feature.followup.FollowUpEditActivity;
import id.mfahmifauzy.tuntas.feature.task.TaskCreateActivity;
import id.mfahmifauzy.tuntas.feature.task.TaskDetailActivity;
import id.mfahmifauzy.tuntas.feature.task.TaskEditActivity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

@RunWith(AndroidJUnit4.class)
public class TaskFollowUpUiInstrumentedTest {
    @Test
    public void taskActivityClassesAreInExpectedPackage() {
        Context context =
                ApplicationProvider.getApplicationContext();
        assertEquals(
                "id.mfahmifauzy.tuntas",
                context.getPackageName()
        );
        assertNotNull(TaskCreateActivity.class);
        assertNotNull(TaskDetailActivity.class);
        assertNotNull(TaskEditActivity.class);
    }

    @Test
    public void followUpActivityClassesAreInExpectedPackage() {
        Context context =
                ApplicationProvider.getApplicationContext();
        assertEquals(
                "id.mfahmifauzy.tuntas",
                context.getPackageName()
        );
        assertNotNull(FollowUpCreateActivity.class);
        assertNotNull(FollowUpDetailActivity.class);
        assertNotNull(FollowUpEditActivity.class);
    }
}
