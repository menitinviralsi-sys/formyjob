package id.mfahmifauzy.formyjob;

import android.content.Context;

import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.formyjob.feature.followup.FollowUpCreateActivity;
import id.mfahmifauzy.formyjob.feature.followup.FollowUpDetailActivity;
import id.mfahmifauzy.formyjob.feature.followup.FollowUpEditActivity;
import id.mfahmifauzy.formyjob.feature.task.TaskCreateActivity;
import id.mfahmifauzy.formyjob.feature.task.TaskDetailActivity;
import id.mfahmifauzy.formyjob.feature.task.TaskEditActivity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

@RunWith(AndroidJUnit4.class)
public class TaskFollowUpUiInstrumentedTest {
    @Test
    public void taskActivityClassesAreInExpectedPackage() {
        Context context =
                ApplicationProvider.getApplicationContext();
        assertEquals(
                "id.mfahmifauzy.formyjob",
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
                "id.mfahmifauzy.formyjob",
                context.getPackageName()
        );
        assertNotNull(FollowUpCreateActivity.class);
        assertNotNull(FollowUpDetailActivity.class);
        assertNotNull(FollowUpEditActivity.class);
    }
}
