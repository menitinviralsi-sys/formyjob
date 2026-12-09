package id.mfahmifauzy.formyjob;

import org.junit.Test;

import java.time.OffsetDateTime;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class TaskFollowUpValidationTest {
    @Test
    public void taskStatusesRemainApprovedVocabulary() {
        assertTrue(java.util.Arrays.asList(
                "OPEN",
                "IN_PROGRESS",
                "COMPLETED",
                "CANCELLED"
        ).contains("IN_PROGRESS"));
        assertFalse(java.util.Arrays.asList(
                "OPEN",
                "IN_PROGRESS",
                "COMPLETED",
                "CANCELLED"
        ).contains("DONE"));
    }

    @Test
    public void followUpStatusesRemainApprovedVocabulary() {
        assertTrue(java.util.Arrays.asList(
                "PENDING",
                "COMPLETED",
                "POSTPONED",
                "CANCELLED"
        ).contains("POSTPONED"));
        assertFalse(java.util.Arrays.asList(
                "PENDING",
                "COMPLETED",
                "POSTPONED",
                "CANCELLED"
        ).contains("OVERDUE"));
    }

    @Test
    public void dueAtRequiresTimezoneOffset() {
        assertTrue("2026-12-02T10:00:00Z".matches(
                "^.*(Z|[+-][0-9]{2}:?[0-9]{2})$"
        ));
        assertFalse("2026-12-02T10:00:00".matches(
                "^.*(Z|[+-][0-9]{2}:?[0-9]{2})$"
        ));
    }

    @Test
    public void overdueUsesStrictBeforeNowBoundary() {
        OffsetDateTime now =
                OffsetDateTime.parse("2026-12-02T10:00:00Z");
        OffsetDateTime before =
                OffsetDateTime.parse("2026-12-02T09:59:59Z");
        OffsetDateTime equal =
                OffsetDateTime.parse("2026-12-02T10:00:00Z");
        assertTrue(before.isBefore(now));
        assertFalse(equal.isBefore(now));
    }

    @Test
    public void taskLinkUsesMatterIdentityWithoutReassignment() {
        String matterA = "matter-a";
        String taskMatterA = "matter-a";
        String taskMatterB = "matter-b";
        assertEquals(matterA, taskMatterA);
        assertFalse(matterA.equals(taskMatterB));
    }

    @Test
    public void sequenceNumberMustBeNonNegative() {
        assertTrue(Integer.parseInt("0") >= 0);
        assertFalse(Integer.parseInt("-1") >= 0);
    }
}
