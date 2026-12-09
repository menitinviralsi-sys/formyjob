package id.mfahmifauzy.formyjob.data.sync;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;

import okhttp3.HttpUrl;
import okhttp3.mockwebserver.Dispatcher;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import okhttp3.mockwebserver.RecordedRequest;
import okhttp3.mockwebserver.SocketPolicy;

public final class SyncRuntimeHttpHarness {
    private final SyncRuntimeTestSession session;
    private final MockWebServer server = new MockWebServer();
    private final BlockingQueue<ResponseSpec> responses = new LinkedBlockingQueue<>();
    private final Map<String, OperationContext> operationContexts = new HashMap<>();
    private final List<RequestRecord> requests = new ArrayList<>();
    private final Set<String> mutatedOperationIds = new HashSet<>();
    private InetAddress bindAddress;
    private int duplicateRequestCount;
    private int duplicateMutationCount;
    private boolean started;

    public SyncRuntimeHttpHarness(SyncRuntimeTestSession session) {
        this.session = session;
    }

    public synchronized String startAndGetBaseUrl() throws IOException {
        if (!started) {
            server.setDispatcher(new Dispatcher() {
                @Override
                public MockResponse dispatch(RecordedRequest request) {
                    return handleRequest(request);
                }
            });
            bindAddress = InetAddress.getByName("127.0.0.1");
            server.start(bindAddress, 0);
            started = true;
        }
        HttpUrl url = server.url("/api/v1/")
                .newBuilder()
                .host("127.0.0.1")
                .build();
        if (!"127.0.0.1".equals(url.host())) {
            throw new IllegalStateException("Runtime HTTP harness must use loopback.");
        }
        return url.toString();
    }

    public synchronized String getBindHost() {
        return bindAddress == null ? null : bindAddress.getHostAddress();
    }

    public synchronized int getPort() {
        return started ? server.getPort() : -1;
    }

    public synchronized void registerOperation(
            String operationId,
            String clientUserId,
            String workspaceId,
            String entityId,
            String entityType,
            int baseRevision
    ) {
        operationContexts.put(operationId, new OperationContext(
                clientUserId,
                workspaceId,
                entityId,
                entityType,
                baseRevision
        ));
    }

    public void enqueueAcknowledgement() {
        responses.add(new ResponseSpec(200, BodyType.ACKNOWLEDGEMENT, true));
    }

    public void enqueueDuplicateOperationReplayAcknowledgement() {
        enqueueAcknowledgement();
    }

    public void enqueueRetryable(int statusCode, boolean mutationCommitted) {
        responses.add(new ResponseSpec(statusCode, BodyType.EMPTY, mutationCommitted));
    }

    public void enqueueUnauthorized() {
        responses.add(new ResponseSpec(401, BodyType.ERROR, false));
    }

    public void enqueueForbidden() {
        responses.add(new ResponseSpec(403, BodyType.ERROR, false));
    }

    public void enqueueRevisionConflict() {
        responses.add(new ResponseSpec(409, BodyType.CONFLICT, false));
    }

    public void enqueueRateLimited(String retryAfterSeconds) {
        if (retryAfterSeconds == null || retryAfterSeconds.trim().isEmpty()) {
            throw new IllegalArgumentException("Retry-After value is required.");
        }
        responses.add(new ResponseSpec(
                429,
                BodyType.ERROR,
                false,
                retryAfterSeconds,
                null
        ));
    }

    public void enqueueServerError(int statusCode) {
        if (statusCode != 500 && statusCode != 503) {
            throw new IllegalArgumentException("Only HTTP 500 and 503 fixtures are supported.");
        }
        enqueueRetryable(statusCode, false);
    }

    public void enqueueConnectionInterruption() {
        responses.add(new ResponseSpec(
                0,
                BodyType.EMPTY,
                false,
                null,
                SocketPolicy.DISCONNECT_AFTER_REQUEST
        ));
    }

    public void enqueueTimeout() {
        responses.add(new ResponseSpec(
                0,
                BodyType.EMPTY,
                false,
                null,
                SocketPolicy.NO_RESPONSE
        ));
    }

    public void enqueueInvalidAcknowledgement() {
        responses.add(new ResponseSpec(200, BodyType.INVALID_ACKNOWLEDGEMENT, false));
    }

    public synchronized int getRequestCount() {
        return requests.size();
    }

    public synchronized int getMutationCount() {
        return mutatedOperationIds.size();
    }

    public synchronized int getDuplicateRequestCount() {
        return duplicateRequestCount;
    }

    public synchronized int getDuplicateMutationCount() {
        return duplicateMutationCount;
    }

    public synchronized List<RequestRecord> getRequests() {
        return Collections.unmodifiableList(new ArrayList<>(requests));
    }

    public synchronized void assertRequestsWereLoopbackOnly() {
        for (RequestRecord request : requests) {
            if (!request.loopbackHost) {
                throw new AssertionError("A request escaped the local test server.");
            }
        }
    }

    public void shutdown() throws IOException {
        if (started) {
            server.shutdown();
            started = false;
        }
    }

    private MockResponse handleRequest(RecordedRequest request) {
        String requestBody = request.getBody().readUtf8();
        JsonObject payload = parseObject(requestBody);
        String operationId = stringValue(payload, "operation_id");
        String clientUserId = session.userIdForAuthorization(
                request.getHeader("Authorization")
        );
        String workspaceId = pathValue(request.getRequestUrl(), "workspaces");
        OperationContext context;
        synchronized (this) {
            context = operationContexts.get(operationId);
        }
        if (workspaceId == null && context != null) {
            workspaceId = context.workspaceId;
        }
        String entityId = context == null ? null : context.entityId;
        int baseRevision = context == null ? 0 : context.baseRevision;
        String entityType = context == null ? "matter" : context.entityType;
        boolean loopbackHost = request.getRequestUrl() != null
                && "127.0.0.1".equals(request.getRequestUrl().host());
        ResponseSpec response = responses.poll();
        if (response == null) {
            response = new ResponseSpec(500, BodyType.EMPTY, false);
        }

        synchronized (this) {
            if (operationId != null) {
                for (RequestRecord prior : requests) {
                    if (operationId.equals(prior.operationId)) {
                        duplicateRequestCount++;
                        break;
                    }
                }
            }
            boolean mutationApplied = false;
            boolean duplicateMutation = false;
            if (response.mutationCommitted && operationId != null) {
                mutationApplied = mutatedOperationIds.add(operationId);
                if (!mutationApplied) {
                    duplicateMutationCount++;
                    duplicateMutation = true;
                }
            }
            requests.add(new RequestRecord(
                    operationId,
                    clientUserId,
                    workspaceId,
                    entityId,
                    response.statusCode,
                    mutationApplied,
                    duplicateMutation,
                    loopbackHost
            ));
        }
        if (response.socketPolicy != null) {
            return new MockResponse().setSocketPolicy(response.socketPolicy);
        }
        MockResponse mockResponse = new MockResponse()
                .setResponseCode(response.statusCode)
                .setHeader("Content-Type", "application/json")
                .setBody(responseBody(
                        response.bodyType,
                        operationId,
                        clientUserId,
                        workspaceId,
                        entityId,
                        entityType,
                        baseRevision,
                        payload
                ));
        if (response.retryAfterSeconds != null) {
            mockResponse.setHeader("Retry-After", response.retryAfterSeconds);
        }
        return mockResponse;
    }

    private String responseBody(
            BodyType bodyType,
            String operationId,
            String clientUserId,
            String workspaceId,
            String entityId,
            String entityType,
            int baseRevision,
            JsonObject requestPayload
    ) {
        if (bodyType == BodyType.EMPTY) {
            return "";
        }
        if (bodyType == BodyType.INVALID_ACKNOWLEDGEMENT) {
            return "{}";
        }
        if (bodyType == BodyType.ERROR) {
            return "{\"detail\":\"fixture unauthorized\"}";
        }
        if (bodyType == BodyType.CONFLICT) {
            JsonObject conflict = new JsonObject();
            conflict.addProperty("error_code", "REVISION_CONFLICT");
            conflict.addProperty("operation_id", operationId);
            conflict.addProperty("conflict_id", UUID.randomUUID().toString());
            conflict.addProperty("entity_type", entityType);
            conflict.addProperty("entity_id", entityId);
            conflict.addProperty("base_revision", baseRevision);
            conflict.addProperty("server_revision", Math.max(2, baseRevision + 1));
            JsonObject serverEntity = new JsonObject();
            serverEntity.addProperty("id", entityId);
            conflict.add("server_entity", serverEntity);
            return conflict.toString();
        }

        JsonObject acknowledgement = new JsonObject();
        acknowledgement.addProperty(
                "id",
                UUID.nameUUIDFromBytes(
                        String.valueOf(operationId).getBytes(StandardCharsets.UTF_8)
                ).toString()
        );
        acknowledgement.addProperty("owner_user_id", clientUserId);
        acknowledgement.addProperty("creator_user_id", clientUserId);
        acknowledgement.add("personal_workspace_id", null);
        acknowledgement.addProperty("team_workspace_id", workspaceId);
        acknowledgement.addProperty(
                "category",
                stringValue(requestPayload, "category") == null
                        ? "OTHER"
                        : stringValue(requestPayload, "category")
        );
        acknowledgement.addProperty(
                "priority",
                stringValue(requestPayload, "priority") == null
                        ? "MEDIUM"
                        : stringValue(requestPayload, "priority")
        );
        acknowledgement.addProperty(
                "status",
                stringValue(requestPayload, "status") == null
                        ? "OPEN"
                        : stringValue(requestPayload, "status")
        );
        acknowledgement.addProperty(
                "title",
                stringValue(requestPayload, "title") == null
                        ? "Runtime fixture"
                        : stringValue(requestPayload, "title")
        );
        acknowledgement.add("description", requestPayload.has("description")
                ? requestPayload.get("description")
                : null);
        acknowledgement.add("due_at", requestPayload.has("due_at")
                ? requestPayload.get("due_at")
                : null);
        acknowledgement.addProperty("revision", 1);
        acknowledgement.addProperty("created_at", "2026-01-01T00:00:00Z");
        acknowledgement.addProperty("updated_at", "2026-01-01T00:00:00Z");
        acknowledgement.add("deleted_at", null);
        acknowledgement.add("deleted_by", null);
        acknowledgement.addProperty("total_tasks", 0);
        acknowledgement.addProperty("completed_tasks", 0);
        acknowledgement.addProperty("pending_tasks", 0);
        acknowledgement.addProperty("calculated_progress_percentage", 0);
        return acknowledgement.toString();
    }

    private JsonObject parseObject(String json) {
        try {
            return JsonParser.parseString(json).getAsJsonObject();
        } catch (RuntimeException exception) {
            return new JsonObject();
        }
    }

    private String pathValue(HttpUrl url, String marker) {
        if (url == null) {
            return null;
        }
        List<String> segments = url.pathSegments();
        int markerIndex = segments.indexOf(marker);
        return markerIndex >= 0 && markerIndex + 1 < segments.size()
                ? segments.get(markerIndex + 1)
                : null;
    }

    private String stringValue(JsonObject object, String key) {
        if (object == null || !object.has(key) || !object.get(key).isJsonPrimitive()) {
            return null;
        }
        return object.get(key).getAsString();
    }

    public static final class RequestRecord {
        public final String operationId;
        public final String clientUserId;
        public final String workspaceId;
        public final String entityId;
        public final int httpStatus;
        public final boolean mutationApplied;
        public final boolean duplicateMutation;
        public final boolean loopbackHost;

        private RequestRecord(
                String operationId,
                String clientUserId,
                String workspaceId,
                String entityId,
                int httpStatus,
                boolean mutationApplied,
                boolean duplicateMutation,
                boolean loopbackHost
        ) {
            this.operationId = operationId;
            this.clientUserId = clientUserId;
            this.workspaceId = workspaceId;
            this.entityId = entityId;
            this.httpStatus = httpStatus;
            this.mutationApplied = mutationApplied;
            this.duplicateMutation = duplicateMutation;
            this.loopbackHost = loopbackHost;
        }
    }

    private static final class OperationContext {
        private final String clientUserId;
        private final String workspaceId;
        private final String entityId;
        private final String entityType;
        private final int baseRevision;

        private OperationContext(
                String clientUserId,
                String workspaceId,
                String entityId,
                String entityType,
                int baseRevision
        ) {
            this.clientUserId = clientUserId;
            this.workspaceId = workspaceId;
            this.entityId = entityId;
            this.entityType = entityType;
            this.baseRevision = baseRevision;
        }
    }

    private enum BodyType {
        ACKNOWLEDGEMENT,
        EMPTY,
        ERROR,
        CONFLICT,
        INVALID_ACKNOWLEDGEMENT
    }

    private static final class ResponseSpec {
        private final int statusCode;
        private final BodyType bodyType;
        private final boolean mutationCommitted;
        private final String retryAfterSeconds;
        private final SocketPolicy socketPolicy;

        private ResponseSpec(int statusCode, BodyType bodyType, boolean mutationCommitted) {
            this(statusCode, bodyType, mutationCommitted, null, null);
        }

        private ResponseSpec(
                int statusCode,
                BodyType bodyType,
                boolean mutationCommitted,
                String retryAfterSeconds,
                SocketPolicy socketPolicy
        ) {
            this.statusCode = statusCode;
            this.bodyType = bodyType;
            this.mutationCommitted = mutationCommitted;
            this.retryAfterSeconds = retryAfterSeconds;
            this.socketPolicy = socketPolicy;
        }
    }
}
