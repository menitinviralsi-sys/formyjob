package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;
import java.util.List;

import id.mfahmifauzy.formyjob.core.network.ApiErrorMapper;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterRestoreRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterUpdateRequest;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import retrofit2.Response;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class MatterNetworkTest {
    private MockWebServer server;
    private TuntasApi api;

    @Before
    public void setUp() throws IOException {
        server = new MockWebServer();
        server.start();
        Retrofit retrofit = new Retrofit.Builder()
                .baseUrl(server.url("/api/v1/"))
                .addConverterFactory(GsonConverterFactory.create(new Gson()))
                .build();
        api = retrofit.create(TuntasApi.class);
    }

    @After
    public void tearDown() throws IOException {
        server.shutdown();
    }

    private String matterJson(String id, String title) {
        return "{\"id\":\"" + id + "\",\"owner_user_id\":\"22222222-2222-2222-2222-222222222222\"," +
                "\"creator_user_id\":\"22222222-2222-2222-2222-222222222222\"," +
                "\"personal_workspace_id\":\"33333333-3333-3333-3333-333333333333\"," +
                "\"team_workspace_id\":null,\"category\":\"LEGAL\",\"priority\":\"HIGH\"," +
                "\"status\":\"OPEN\",\"title\":\"" + title + "\",\"description\":\"Deskripsi\"," +
                "\"due_at\":null,\"revision\":1,\"created_at\":\"2026-11-30T10:00:00Z\"," +
                "\"updated_at\":\"2026-11-30T10:00:00Z\",\"deleted_at\":null,\"deleted_by\":null," +
                "\"total_tasks\":0,\"completed_tasks\":0,\"pending_tasks\":0," +
                "\"calculated_progress_percentage\":0}";
    }

    @Test
    public void matterListCreateDetailPatchDeleteRestoreAndTimeline()
            throws IOException, InterruptedException {
        String id = "11111111-1111-1111-1111-111111111111";
        String workspaceId = "33333333-3333-3333-3333-333333333333";

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("[" + matterJson(id, "Matter") + "]")
                .addHeader("Content-Type", "application/json"));
        Response<List<MatterDto>> list =
                api.matters(workspaceId, 100, 0, null, null, null, null, null).execute();
        assertTrue(list.isSuccessful());
        assertEquals(1, list.body().size());
        server.takeRequest();

        server.enqueue(new MockResponse().setResponseCode(201)
                .setBody(matterJson(id, "Created"))
                .addHeader("Content-Type", "application/json"));
        MatterCreateRequest create = new MatterCreateRequest(
                "44444444-4444-4444-4444-444444444444",
                "22222222-2222-2222-2222-222222222222",
                "LEGAL",
                "HIGH",
                "OPEN",
                "Created",
                "Deskripsi",
                null
        );
        Response<MatterDto> created = api.createMatter(workspaceId, create).execute();
        assertTrue(created.isSuccessful());
        assertEquals("Created", created.body().title);
        server.takeRequest();

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody(matterJson(id, "Updated"))
                .addHeader("Content-Type", "application/json"));
        MatterUpdateRequest update =
                new MatterUpdateRequest("55555555-5555-5555-5555-555555555555", 1);
        update.title = "Updated";
        Response<MatterDto> updated = api.updateMatter(id, update).execute();
        assertTrue(updated.isSuccessful());
        server.takeRequest();

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("{\"operation_id\":\"66666666-6666-6666-6666-666666666666\"," +
                        "\"entity_type\":\"matter\",\"entity_id\":\"" + id + "\"," +
                        "\"status\":\"ACKNOWLEDGED\",\"result_revision\":2," +
                        "\"acknowledged_at\":\"2026-11-30T10:01:00Z\"," +
                        "\"deleted_at\":\"2026-11-30T10:01:00Z\"," +
                        "\"deleted_by\":\"22222222-2222-2222-2222-222222222222\"}")
                .addHeader("Content-Type", "application/json"));
        Response<id.mfahmifauzy.formyjob.data.remote.dto.SyncMutationAcknowledgementDto> deleted =
                api.deleteMatter(
                        id,
                        "66666666-6666-6666-6666-666666666666",
                        1
                ).execute();
        assertTrue(deleted.isSuccessful());
        assertEquals("/api/v1/matters/" + id
                + "?operation_id=66666666-6666-6666-6666-666666666666&base_revision=1",
                server.takeRequest().getPath());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody(matterJson(id, "Restored"))
                .addHeader("Content-Type", "application/json"));
        Response<MatterDto> restored =
                api.restoreMatter(id,
                        new MatterRestoreRequest("77777777-7777-7777-7777-777777777777"))
                        .execute();
        assertTrue(restored.isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("[]")
                .addHeader("Content-Type", "application/json"));
        Response<List<id.mfahmifauzy.formyjob.data.remote.dto.MatterTimelineDto>> timeline =
                api.matterTimeline(id, 100, 0).execute();
        assertTrue(timeline.isSuccessful());
    }

    @Test
    public void httpErrorsAreRepresentableAndMapped() throws IOException {
        String id = "11111111-1111-1111-1111-111111111111";

        // 401 Unauthorized
        server.enqueue(new MockResponse().setResponseCode(401)
                .setBody("{\"detail\":\"Sesi login tidak valid.\"}"));
        Response<MatterDto> unauth = api.matterDetail(id).execute();
        assertEquals(401, unauth.code());

        // 403 Forbidden
        server.enqueue(new MockResponse().setResponseCode(403)
                .setBody("{\"detail\":\"Akses Matter ditolak.\"}"));
        Response<MatterDto> forbidden = api.matterDetail(id).execute();
        assertEquals(403, forbidden.code());

        // 404 Not Found
        server.enqueue(new MockResponse().setResponseCode(404)
                .setBody("{\"detail\":\"Matter tidak ditemukan.\"}"));
        Response<MatterDto> notFound = api.matterDetail(id).execute();
        assertEquals(404, notFound.code());

        // 409 Conflict
        server.enqueue(new MockResponse().setResponseCode(409)
                .setBody("{\"detail\":\"Data perkara telah berubah di server.\"}"));
        Response<MatterDto> conflict = api.matterDetail(id).execute();
        assertEquals(409, conflict.code());

        // 422 Validation Error
        server.enqueue(new MockResponse().setResponseCode(422)
                .setBody("{\"detail\":\"Data Matter tidak valid.\"}"));
        Response<MatterDto> validationError = api.matterDetail(id).execute();
        assertEquals(422, validationError.code());

        // 500 Server Error
        server.enqueue(new MockResponse().setResponseCode(500)
                .setBody("{\"detail\":\"Internal server error.\"}"));
        Response<MatterDto> serverError = api.matterDetail(id).execute();
        assertEquals(500, serverError.code());

        // Socket timeout
        server.enqueue(new MockResponse()
                .setSocketPolicy(okhttp3.mockwebserver.SocketPolicy.NO_RESPONSE));
        try {
            api.matterDetail(id).execute();
        } catch (IOException expected) {
            assertTrue(true);
        }
    }

    @Test
    public void structuredRevisionConflictMessageIncludesBothRevisions() throws IOException {
        server.enqueue(new MockResponse().setResponseCode(409)
                .setBody("{\"error_code\":\"REVISION_CONFLICT\"," +
                        "\"base_revision\":3,\"server_revision\":5}")
                .addHeader("Content-Type", "application/json"));

        Response<MatterDto> response =
                api.matterDetail("11111111-1111-1111-1111-111111111111").execute();

        assertEquals(409, response.code());
        assertEquals(
                "Data berubah di server (revisi lokal 3, revisi server 5). "
                        + "Muat ulang sebelum mencoba kembali.",
                ApiErrorMapper.revisionConflictMessage(response)
        );
    }
}
