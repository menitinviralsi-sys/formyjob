package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.Test;

import id.mfahmifauzy.formyjob.data.remote.dto.MatterDto;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

public class MatterDtoMapperTest {
    @Test
    public void matterResponseMapsServerFields() {
        String json =
                "{\"id\":\"11111111-1111-1111-1111-111111111111\"," +
                "\"owner_user_id\":\"22222222-2222-2222-2222-222222222222\"," +
                "\"creator_user_id\":\"22222222-2222-2222-2222-222222222222\"," +
                "\"personal_workspace_id\":\"33333333-3333-3333-3333-333333333333\"," +
                "\"team_workspace_id\":null,\"category\":\"LEGAL\",\"priority\":\"HIGH\"," +
                "\"status\":\"OPEN\",\"title\":\"Perkara Test\",\"description\":\"Deskripsi\"," +
                "\"due_at\":\"2026-12-01T10:00:00Z\",\"revision\":3," +
                "\"created_at\":\"2026-11-30T10:00:00Z\",\"updated_at\":\"2026-11-30T11:00:00Z\"," +
                "\"deleted_at\":null,\"deleted_by\":null,\"total_tasks\":4," +
                "\"completed_tasks\":2,\"pending_tasks\":2,\"calculated_progress_percentage\":50}";
        MatterDto dto = new Gson().fromJson(json, MatterDto.class);
        assertNotNull(dto);
        assertEquals("Perkara Test", dto.title);
        assertEquals("OPEN", dto.status);
        assertEquals(3, dto.revision);
        assertEquals(50, dto.calculated_progress_percentage);
    }
}
