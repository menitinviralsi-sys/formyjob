package id.mfahmifauzy.formyjob.feature.followup;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class FollowUpUiTextTest {
    @Test
    public void localizesTechnicalFollowUpNameVariants() {
        assertEquals(
                "Tindak Lanjut, Tindak Lanjut, Tindak Lanjut",
                FollowUpUiText.localizeTechnicalName(
                        "FollowUp, Follow-up, follow up",
                        "Tindak Lanjut"
                )
        );
    }
}
