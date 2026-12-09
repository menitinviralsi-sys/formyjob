package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;
import java.util.List;

import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskUpdateRequest;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import retrofit2.Response;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class TaskNetworkTest {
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

    private String taskJson(String id, String title, String status) {
        return "{"
                + "\"id\":\"" + id + "\","
                + "\"matter_id\":\"22222222-2222-2222-2222-222222222222\","
                + "\"assignee_user_id\":null,"
                + "\"title\":\"" + title + "\","
                + "\"description\":\"Deskripsi Task\","
                + "\"status\":\"" + status + "\","
                + "\"sequence_number\":1,"
                + "\"due_at\":\"2026-12-02T10:00:00Z\","
                + "\"revision\":1,"
                + "\"created_at\":\"2026-12-01T10:00:00Z\","
                + "\"updated_at\":\"2026-12-01T10:00:00Z\","
                + "\"deleted_at\":null,"
                + "\"deleted_by\":null"
                + "}";
    }

    @Test
    public void taskCrudEndpointsAndConflictError() throws IOException {
        String matterId = "22222222-2222-2222-2222-222222222222";
        String taskId = "11111111-1111-1111-1111-111111111111";

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("[" + taskJson(taskId, "Task", "OPEN") + "]")
                .addHeader("Content-Type", "application/json"));
        Response<List<TaskDto>> list =
                api.tasks(matterId, 100, 0, null, null, null, null, null)
                        .execute();
        assertTrue(list.isSuccessful());
        assertEquals(1, list.body().size());

        server.enqueue(new MockResponse().setResponseCode(201)
                .setBody(taskJson(taskId, "Created", "OPEN"))
                .addHeader("Content-Type", "application/json"));
        TaskCreateRequest create =
                new TaskCreateRequest(
                        "33333333-3333-3333-3333-333333333333",
                        "Created"
                );
        Response<TaskDto> created =
                api.createTask(matterId, create).execute();
        assertTrue(created.isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody(taskJson(taskId, "Updated", "COMPLETED"))
                .addHeader("Content-Type", "application/json"));
        TaskUpdateRequest update =
                new TaskUpdateRequest(
                        "44444444-4444-4444-4444-444444444444",
                        1
                );
        update.status = "COMPLETED";
        Response<TaskDto> updated =
                api.updateTask(taskId, update).execute();
        assertTrue(updated.isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody("{\"operation_id\":\"55555555-5555-5555-5555-555555555555\"," +
                        "\"entity_type\":\"task\",\"entity_id\":\"" + taskId + "\"," +
                        "\"status\":\"ACKNOWLEDGED\",\"result_revision\":2," +
                        "\"acknowledged_at\":\"2026-11-30T10:01:00Z\"," +
                        "\"deleted_at\":\"2026-11-30T10:01:00Z\"," +
                        "\"deleted_by\":\"22222222-2222-2222-2222-222222222222\"}")
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.deleteTask(
                taskId,
                "55555555-5555-5555-5555-555555555555",
                1
        ).execute().isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(200)
                .setBody(taskJson(taskId, "Restored", "OPEN"))
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.restoreTask(
                taskId,
                "66666666-6666-6666-6666-666666666666"
        ).execute().isSuccessful());

        server.enqueue(new MockResponse().setResponseCode(409)
                .setBody("{\"detail\":\"stale revision\"}")
                .addHeader("Content-Type", "application/json"));
        Response<TaskDto> conflict =
                api.taskDetail(taskId).execute();
        assertEquals(409, conflict.code());
    }
}
