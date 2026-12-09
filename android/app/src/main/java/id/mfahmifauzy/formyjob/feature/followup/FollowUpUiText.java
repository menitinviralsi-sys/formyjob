package id.mfahmifauzy.formyjob.feature.followup;

import android.content.Context;
import android.text.TextUtils;

import id.mfahmifauzy.formyjob.R;

public final class FollowUpUiText {
    private static final String[] TECHNICAL_NAMES = {
            "FollowUp",
            "Follow-up",
            "follow-up",
            "Follow up",
            "follow up",
            "followup"
    };

    private FollowUpUiText() {
    }

    public static String formatError(
            Context context,
            String message,
            int fallbackResource
    ) {
        String displayMessage = TextUtils.isEmpty(message)
                ? context.getString(fallbackResource)
                : message;
        return localizeTechnicalName(
                displayMessage,
                context.getString(R.string.follow_up_label)
        );
    }

    static String localizeTechnicalName(String message, String displayLabel) {
        String localizedMessage = message;
        for (String technicalName : TECHNICAL_NAMES) {
            localizedMessage = localizedMessage.replace(technicalName, displayLabel);
        }
        return localizedMessage;
    }
}
