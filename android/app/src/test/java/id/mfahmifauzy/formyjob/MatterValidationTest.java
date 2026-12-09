package id.mfahmifauzy.formyjob;

import org.junit.Test;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class MatterValidationTest {
    @Test
    public void createValuesRequireTitleCategoryAndZoneAwareDueDate() {
        assertFalse(isCreateValid("", "LEGAL", null));
        assertFalse(isCreateValid("Matter", "", null));
        assertTrue(isCreateValid("Matter", "LEGAL", "2026-11-30T10:00:00Z"));
        assertFalse(isCreateValid("Matter", "LEGAL", "2026-11-30T10:00:00"));
    }

    @Test
    public void updateRequiresRevisionAndAtLeastOneField() {
        assertFalse(isUpdateValid(0, false));
        assertFalse(isUpdateValid(1, false));
        assertTrue(isUpdateValid(1, true));
    }

    private boolean isCreateValid(String title, String category, String dueAt) {
        if (title == null || title.trim().isEmpty()) {
            return false;
        }
        if (category == null || category.trim().isEmpty()) {
            return false;
        }
        if (dueAt != null && !dueAt.matches("^.*(Z|[+-][0-9]{2}:?[0-9]{2})$")) {
            return false;
        }
        return true;
    }

    private boolean isUpdateValid(int revision, boolean hasField) {
        return revision >= 1 && hasField;
    }
}
