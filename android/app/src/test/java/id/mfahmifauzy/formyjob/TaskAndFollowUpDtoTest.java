package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.Test;

import id.mfahmifauzy.formyjob.data.remote.dto.TaskDto;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpDto;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

public class TaskAndFollowUpDtoTest {
    @Test
    public void taskDtoMapsActualFields() {
        String json = "{"
                + "\"id\":\"11111111-1111-1111-1111-111111111111\","
                + "\"matter_id\":\"22222222-2222-2222-2222-222222222222\","
                + "\"assignee_user_id\":null,"
                + "\"title\":\"Siapkan berkas\","
                + "\"description\":\"Berkas pertama\","
                + "\"status\":\"OPEN\","
                + "\"sequence_number\":1,"
                + "\"due_at\":\"2026-12-02T10:00:00Z\","
                + "\"revision\":2,"
                + "\"created_at\":\"2026-12-01T10:00:00Z\","
                + "\"updated_at\":\"2026-12-01T10:00:00Z\","
                + "\"deleted_at\":null,"
                + "\"deleted_by\":null"
                + "}";
        TaskDto dto = new Gson().fromJson(json, TaskDto.class);
        assertEquals("11111111-1111-1111-1111-111111111111", dto.id);
        assertEquals("Siapkan berkas", dto.title);
        assertEquals("OPEN", dto.status);
        assertEquals(2, dto.revision);
        assertEquals(Integer.valueOf(1), dto.sequence_number);
        assertNull(dto.assignee_user_id);
    }

    @Test
    public void followUpDtoMapsRescheduleAndCompletionFields() {
        String json = "{"
                + "\"id\":\"33333333-3333-3333-3333-333333333333\","
                + "\"matter_id\":\"22222222-2222-2222-2222-222222222222\","
                + "\"task_id\":\"11111111-1111-1111-1111-111111111111\","
                + "\"owner_user_id\":\"44444444-4444-4444-4444-444444444444\","
                + "\"note\":\"Telepon klien\","
                + "\"status\":\"COMPLETED\","
                + "\"due_at\":\"2026-12-02T10:00:00Z\","
                + "\"previous_due_at\":\"2026-12-01T10:00:00Z\","
                + "\"completed_at\":\"2026-12-01T11:00:00Z\","
                + "\"revision\":3,"
                + "\"created_at\":\"2026-12-01T10:00:00Z\","
                + "\"updated_at\":\"2026-12-01T11:00:00Z\","
                + "\"deleted_at\":null,"
                + "\"deleted_by\":null"
                + "}";
        FollowUpDto dto = new Gson().fromJson(json, FollowUpDto.class);
        assertEquals("33333333-3333-3333-3333-333333333333", dto.id);
        assertEquals("11111111-1111-1111-1111-111111111111", dto.task_id);
        assertEquals("COMPLETED", dto.status);
        assertEquals("2026-12-01T10:00:00Z", dto.previous_due_at);
        assertEquals("2026-12-01T11:00:00Z", dto.completed_at);
    }
}
