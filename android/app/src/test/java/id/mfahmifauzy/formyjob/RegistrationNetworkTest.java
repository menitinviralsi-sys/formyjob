package id.mfahmifauzy.formyjob;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;
import java.util.Arrays;

import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationAcceptRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpVerifyRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationResponse;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import okhttp3.mockwebserver.RecordedRequest;
import retrofit2.Response;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class RegistrationNetworkTest {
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
    public void publicRegistrationAndOtpRequestsMap() throws IOException {
        server.enqueue(new MockResponse()
                .setResponseCode(202)
                .setBody("{\"status\":\"If eligible, code sent\"}")
                .addHeader("Content-Type", "application/json"));
        Response<okhttp3.ResponseBody> otp =
                api.requestRegistrationOtp(
                        new RegistrationOtpRequest("user@example.com")
                ).execute();
        assertTrue(otp.isSuccessful());

        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"status\":\"VERIFIED\"}")
                .addHeader("Content-Type", "application/json"));
        Response<okhttp3.ResponseBody> verified =
                api.verifyRegistrationOtp(
                        new RegistrationOtpVerifyRequest(
                                "user@example.com",
                                "12345678"
                        )
                ).execute();
        assertTrue(verified.isSuccessful());

        server.enqueue(new MockResponse()
                .setResponseCode(201)
                .setBody("{\"id\":\"11111111-1111-1111-1111-111111111111\","
                        + "\"email\":\"user@example.com\","
                        + "\"global_role\":\"PERSONAL\"}")
                .addHeader("Content-Type", "application/json"));
        Response<RegistrationResponse> registered =
                api.registerAccount(
                        new RegistrationRequest(
                                "user@example.com",
                                "12345678",
                                "Tuntas-registration-password",
                                "Tuntas-registration-password"
                        )
                ).execute();
        assertTrue(registered.isSuccessful());
        assertEquals(
                "PERSONAL",
                registered.body().global_role
        );
    }

    @Test
    public void invitationCrudAndAcceptanceMap()
            throws IOException, InterruptedException {
        String invitationId =
                "22222222-2222-2222-2222-222222222222";
        server.enqueue(new MockResponse()
                .setResponseCode(201)
                .setBody("{\"id\":\"" + invitationId + "\","
                        + "\"email_normalized\":\"staff@example.com\","
                        + "\"invitation_type\":\"STAFF\","
                        + "\"global_role\":\"MEMBER\","
                        + "\"workspace_role\":\"MEMBER\","
                        + "\"team_workspace_id\":\"33333333-3333-3333-3333-333333333333\","
                        + "\"status\":\"PENDING\","
                        + "\"expires_at\":\"2026-12-02T10:00:00Z\","
                        + "\"resend_count\":0,"
                        + "\"last_sent_at\":\"2026-12-01T10:00:00Z\","
                        + "\"accepted_at\":null,"
                        + "\"revoked_at\":null}")
                .addHeader("Content-Type", "application/json"));
        Response<InvitationDto> created =
                api.createInvitation(
                        "STAFF",
                        new InvitationCreateRequest(
                                "staff@example.com",
                                Arrays.asList(
                                        "33333333-3333-3333-3333-333333333333"
                                )
                        )
                ).execute();
        assertTrue(created.isSuccessful());

        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("[]")
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.listInvitations("STAFF").execute()
                .isSuccessful());

        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"status\":\"PENDING\"}")
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.resendInvitation(invitationId).execute()
                .isSuccessful());

        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"status\":\"REVOKED\"}")
                .addHeader("Content-Type", "application/json"));
        assertTrue(api.revokeInvitation(invitationId).execute()
                .isSuccessful());

        server.enqueue(new MockResponse()
                .setResponseCode(200)
                .setBody("{\"status\":\"ACCEPTED\"}")
                .addHeader("Content-Type", "application/json"));
        Response<okhttp3.ResponseBody> accepted =
                api.acceptInvitation(
                        invitationId,
                        new InvitationAcceptRequest(
                                "staff@example.com",
                                "Tuntas-staff-password",
                                "Tuntas-staff-password",
                                "verified-invitation-grant"
                        )
                ).execute();
        assertTrue(accepted.isSuccessful());
        for (int requestIndex = 0; requestIndex < 4; requestIndex++) {
            server.takeRequest();
        }
        RecordedRequest acceptRequest = server.takeRequest();
        String acceptBody = acceptRequest.getBody().readUtf8();
        assertTrue(acceptBody.contains("\"grant_id\":\"verified-invitation-grant\""));
        assertFalse(acceptBody.contains("\"otp\""));
    }
}
