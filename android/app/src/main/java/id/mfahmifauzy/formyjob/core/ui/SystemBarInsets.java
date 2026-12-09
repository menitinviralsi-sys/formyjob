package id.mfahmifauzy.formyjob.core.ui;

import android.app.Activity;
import android.view.View;
import android.view.Window;

import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import androidx.core.content.ContextCompat;

import id.mfahmifauzy.formyjob.R;

public final class SystemBarInsets {
    private SystemBarInsets() {
    }

    public static void apply(Activity activity) {
        Window window = activity.getWindow();
        WindowCompat.setDecorFitsSystemWindows(window, false);

        int systemBarColor =
                ContextCompat.getColor(activity, R.color.tuntas_primary);
        window.setStatusBarColor(systemBarColor);
        window.setNavigationBarColor(systemBarColor);

        WindowInsetsControllerCompat controller =
                WindowCompat.getInsetsController(window, window.getDecorView());
        controller.setAppearanceLightStatusBars(false);
        controller.setAppearanceLightNavigationBars(false);

        View content = activity.findViewById(android.R.id.content);
        content.setBackgroundColor(systemBarColor);

        int originalLeft = content.getPaddingLeft();
        int originalTop = content.getPaddingTop();
        int originalRight = content.getPaddingRight();
        int originalBottom = content.getPaddingBottom();

        ViewCompat.setOnApplyWindowInsetsListener(content, (view, windowInsets) -> {
            Insets safeInsets = windowInsets.getInsets(
                    WindowInsetsCompat.Type.systemBars()
                            | WindowInsetsCompat.Type.displayCutout()
            );
            view.setPadding(
                    originalLeft + safeInsets.left,
                    originalTop + safeInsets.top,
                    originalRight + safeInsets.right,
                    originalBottom + safeInsets.bottom
            );
            return windowInsets;
        });
        ViewCompat.requestApplyInsets(content);
    }
}
