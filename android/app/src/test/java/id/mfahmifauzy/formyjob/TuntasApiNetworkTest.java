package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.LoginRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.OrganizationPositionDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TokenResponse;
import id.mfahmifauzy.formyjob.data.remote.dto.RefreshRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.UserDto;
import id.mfahmifauzy.formyjob.data.remote.dto.WorkspaceDto;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import retrofit2.Response;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

public class TuntasApiNetworkTest {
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

    @Test
    public void loginRequestAndResponseAreParsed() throws IOException {
        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"access_token\":\"access\",\"refresh_token\":\"refresh\",\"token_type\":\"bearer\",\"expires_in\":900}")
                .addHeader("Content-Type", "application/json"));
        Response<TokenResponse> response =
                api.login(new LoginRequest("user@example.com", "password")).execute();
        assertTrue(response.isSuccessful());
        assertNotNull(response.body());
        assertEquals("access", response.body().access_token);
        assertEquals("refresh", response.body().refresh_token);
    }

    @Test
    public void meAndWorkspaceResponsesAreParsed() throws IOException {
        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"id\":\"11111111-1111-1111-1111-111111111111\",\"email\":\"user@example.com\",\"global_role\":\"MEMBER\",\"account_status\":\"ACTIVE\",\"last_login_at\":\"2026-11-30T12:00:00Z\"}")
                .addHeader("Content-Type", "application/json"));
        Response<UserDto> me = api.me().execute();
        assertTrue(me.isSuccessful());
        assertEquals("MEMBER", me.body().global_role);

        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("[{\"id\":\"22222222-2222-2222-2222-222222222222\",\"workspace_type\":\"PERSONAL\",\"name\":\"Personal Workspace\",\"status\":\"ACTIVE\",\"workspace_role\":\"OWNER\",\"revision\":1,\"mutations_allowed\":true}]")
                .addHeader("Content-Type", "application/json"));
        Response<List<WorkspaceDto>> workspaces = api.workspaces().execute();
        assertTrue(workspaces.isSuccessful());
        assertEquals(1, workspaces.body().size());
        assertEquals("Personal Workspace", workspaces.body().get(0).name);
    }

    @Test
    public void organizationPositionPermissionsAreReadFromServerResponse()
            throws IOException, InterruptedException {
        String workspaceId = "22222222-2222-2222-2222-222222222222";
        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"workspace_id\":\"" + workspaceId
                        + "\",\"organization_position\":\"MANAGER\","
                        + "\"workspace_role\":\"ADMIN\","
                        + "\"can_invite_manager\":false,"
                        + "\"can_invite_spv\":true,"
                        + "\"can_invite_staff\":false,"
                        + "\"can_manage_personnel\":true}")
                .addHeader("Content-Type", "application/json"));

        Response<OrganizationPositionDto> response =
                api.organizationPosition(workspaceId).execute();

        assertTrue(response.isSuccessful());
        assertNotNull(response.body());
        assertEquals("MANAGER", response.body().organization_position);
        assertEquals(
                java.util.Collections.singletonList("SPV"),
                response.body().getAllowedInvitationTypes()
        );
        assertEquals(
                "/api/v1/workspaces/" + workspaceId + "/organization-position",
                server.takeRequest().getPath()
        );
    }

    @Test
    public void unauthorizedResponseIsRejected() {
        server.enqueue(new MockResponse()
                .setResponseCode(401)
                .setBody("{\"detail\":\"Invalid refresh session\"}")
                .addHeader("Content-Type", "application/json"));
        try {
            Response<UserDto> me = api.me().execute();
            assertEquals(401, me.code());
        } catch (IOException exception) {
            throw new AssertionError(exception);
        }
    }

    @Test
    public void refreshRequestAndConcurrentResponseAreHandled() throws InterruptedException {
        for (int index = 0; index < 2; index++) {
            server.enqueue(new MockResponse()
                    .setResponseCode(200)
                    .setBody("{\"access_token\":\"access-" + index + "\",\"refresh_token\":\"refresh-" + index + "\",\"token_type\":\"bearer\",\"expires_in\":900}")
                    .addHeader("Content-Type", "application/json"));
        }
        ExecutorService executor = Executors.newFixedThreadPool(2);
        CountDownLatch latch = new CountDownLatch(2);
        AtomicInteger successful = new AtomicInteger();
        for (int index = 0; index < 2; index++) {
            executor.execute(() -> {
                try {
                    Response<TokenResponse> response =
                            api.refresh(new RefreshRequest("refresh-old")).execute();
                    if (response.isSuccessful() && response.body() != null) {
                        successful.incrementAndGet();
                    }
                } catch (IOException ignored) {
                } finally {
                    latch.countDown();
                }
            });
        }
        latch.await();
        executor.shutdown();
        assertEquals(2, successful.get());
    }
}
