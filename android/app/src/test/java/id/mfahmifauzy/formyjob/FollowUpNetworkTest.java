package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;
import java.util.List;

import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpDto;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpUpdateRequest;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import retrofit2.Response;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class FollowUpNetworkTest {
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

    private String followUpJson(
            String id,
            String status,
            String dueAt
    ) {
        return "{"
                + "\"id\":\"" + id + "\","
                + "\"matter_id\":\"22222222-2222-2222-2222-222222222222\","
                + "\"task_id\":\"11111111-1111-1111-1111-111111111111\","
                + "\"owner_user_id\":\"44444444-4444-4444-4444-444444444444\","
                + "\"note\":\"Telepon klien\","
                + "\"status\":\"" + status + "\","
                + "\"due_at\":\"" + dueAt + "\","
                + "\"previous_due_at\":\"2026-12-01T10:00:00Z\","
                + "\"completed_at\":null,"
                + "\"revision\":1,"
                + "\"created_at\":\"2026-12-01T10:00:00Z\","
                + "\"updated_at\":\"2026-12-01T10:00:00Z\","
                + "\"deleted_at\":null,"
                + "\"deleted_by\":null"
                + "}";
    }

    @Test
    public void followUpCrudAndRescheduleEndpoints() throws IOException {
        String matterId =
                "22222222-2222-2222-2222-222222222222";
        String followUpId =
                "33333333-3333-3333-3333-333333333333";

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("[" + followUpJson(
                        followUpId,
                        "PENDING",
                        "2026-12-02T10:00:00Z"
                ) + "]")
                .addHeader("Content-Type", "application/json"));
        Response<List<FollowUpDto>> list =
                api.followUps(
                        matterId,
                        100,
                        0,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null
                ).execute();
        assertTrue(list.isSuccessful());
        assertEquals(1, list.body().size());

        server.enqueue(new MockResponse().setResponseCode(201)
                .setBody(followUpJson(
                        followUpId,
                        "PENDING",
                        "2026-12-02T10:00:00Z"
                ))
                .addHeader("Content-Type", "application/json"));
        FollowUpCreateRequest create =
                new FollowUpCreateRequest(
                        "55555555-5555-5555-5555-555555555555",
                        "2026-12-02T10:00:00Z"
                );
        create.task_id =
                "11111111-1111-1111-1111-111111111111";
        create.note = "Telepon klien";
        create.status = "PENDING";
        Response<FollowUpDto> created =
                api.createFollowUp(matterId, create).execute();
        assertTrue(created.isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody(followUpJson(
                        followUpId,
                        "POSTPONED",
                        "2026-12-03T10:00:00Z"
                ))
                .addHeader("Content-Type", "application/json"));
        FollowUpUpdateRequest update =
                new FollowUpUpdateRequest(
                        "66666666-6666-6666-6666-666666666666",
                        1
                );
        update.status = "POSTPONED";
        update.due_at = "2026-12-03T10:00:00Z";
        Response<FollowUpDto> updated =
                api.updateFollowUp(followUpId, update).execute();
        assertTrue(updated.isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("{\"operation_id\":\"77777777-7777-7777-7777-777777777777\"," +
                        "\"entity_type\":\"follow_up\",\"entity_id\":\"" + followUpId + "\"," +
                        "\"status\":\"ACKNOWLEDGED\",\"result_revision\":2," +
                        "\"acknowledged_at\":\"2026-11-30T10:01:00Z\"," +
                        "\"deleted_at\":\"2026-11-30T10:01:00Z\"," +
                        "\"deleted_by\":\"22222222-2222-2222-2222-222222222222\"}")
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.deleteFollowUp(
                followUpId,
                "77777777-7777-7777-7777-777777777777",
                1
        ).execute().isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody(followUpJson(
                        followUpId,
                        "PENDING",
                        "2026-12-02T10:00:00Z"
                ))
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.restoreFollowUp(
                followUpId,
                "88888888-8888-8888-8888-888888888888"
        ).execute().isSuccessful());
    }
}
