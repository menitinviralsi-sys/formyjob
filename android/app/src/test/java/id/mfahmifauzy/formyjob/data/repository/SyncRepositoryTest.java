package id.mfahmifauzy.formyjob.data.repository;

import org.junit.Test;

import java.util.Arrays;
import java.util.List;
import java.util.Map;

import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertNull;

public class SyncRepositoryTest {
    @Test
    public void retryCreatesNewOperationIdsAndRewiresFailedDependencies() {
        SyncOutboxEntity parent = failedOperation(
                "parent",
                "matter",
                "matter-local",
                null,
                "{\"operation_id\":\"parent\"}"
        );
        SyncOutboxEntity child = failedOperation(
                "child",
                "task",
                "task-local",
                "parent",
                "{\"operation_id\":\"child\"}"
        );

        List<SyncOutboxEntity> retries = SyncRepository.createRetryOperations(
                Arrays.asList(parent, child),
                "user",
                500L
        );

        assertEquals(2, retries.size());
        SyncOutboxEntity parentRetry = retries.get(0);
        SyncOutboxEntity childRetry = retries.get(1);
        assertNotEquals(parent.operationId, parentRetry.operationId);
        assertNotEquals(child.operationId, childRetry.operationId);
        assertEquals(parent.operationId, parentRetry.retryOfOperationId);
        assertEquals(child.operationId, childRetry.retryOfOperationId);
        assertEquals(parentRetry.operationId, childRetry.dependsOnOperationId);
        assertEquals(
                parentRetry.operationId,
                com.google.gson.JsonParser.parseString(parentRetry.payloadJson)
                        .getAsJsonObject().get("operation_id").getAsString()
        );
        assertNull(parentRetry.dependsOnOperationId);
        assertEquals("PENDING", childRetry.syncStatus);
        assertEquals(500L, childRetry.createdAt);
    }

    @Test
    public void retryLimitKeepsOriginalIdempotencyKeyForAmbiguousServerOutcome() {
        SyncOutboxEntity operation = failedOperation(
                "ambiguous",
                "matter",
                "matter-local",
                null,
                "{\"operation_id\":\"ambiguous\"}"
        );
        operation.lastErrorCode = "RETRY_LIMIT";

        Map<String, String> replacementIds =
                SyncRepository.createReplacementIds(Arrays.asList(operation));

        assertEquals(operation.operationId, replacementIds.get(operation.operationId));
        assertEquals(
                0,
                SyncRepository.createRetryOperations(
                        Arrays.asList(operation),
                        "user",
                        500L,
                        replacementIds
                ).size()
        );
    }

    private SyncOutboxEntity failedOperation(
            String operationId,
            String entityType,
            String entityId,
            String dependencyId,
            String payload
    ) {
        return new SyncOutboxEntity(
                operationId,
                "user",
                "workspace",
                null,
                entityType,
                entityId,
                null,
                "CREATE",
                payload,
                1,
                null,
                dependencyId,
                null,
                "FAILED",
                100L,
                200L,
                3,
                300L,
                "HTTP_422",
                "Rejected"
        );
    }
}
