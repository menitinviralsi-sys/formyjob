package id.mfahmifauzy.formyjob.feature.matter;

import android.os.Bundle;
import android.view.View;
import android.widget.TextView;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.progressindicator.CircularProgressIndicator;

import java.util.List;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.core.ui.SystemBarInsets;
import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterTimelineDto;

public class MatterTimelineActivity extends AppCompatActivity {
    public static final String EXTRA_MATTER_ID = "matter_id";

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_matter_timeline);
        SystemBarInsets.apply(this);

        MaterialToolbar toolbar = findViewById(R.id.matter_timeline_toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());
        TextView content = findViewById(R.id.matter_timeline_content);
        TextView empty = findViewById(R.id.matter_timeline_empty);
        CircularProgressIndicator progress =
                findViewById(R.id.matter_timeline_progress);

        String matterId = getIntent().getStringExtra(EXTRA_MATTER_ID);
        if (matterId == null) {
            finish();
            return;
        }

        progress.setVisibility(View.VISIBLE);
        AppContainer container =
                ((TuntasApplication) getApplication()).getAppContainer();
        container.getExecutor().execute(() -> {
            try {
                List<MatterTimelineDto> timeline =
                        container.getMatterRepository()
                                .getTimeline(matterId, 100, 0);
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    if (timeline.isEmpty()) {
                        empty.setVisibility(View.VISIBLE);
                        content.setVisibility(View.GONE);
                    } else {
                        empty.setVisibility(View.GONE);
                        content.setVisibility(View.VISIBLE);
                        StringBuilder builder = new StringBuilder();
                        for (MatterTimelineDto event : timeline) {
                            builder.append(event.action_type)
                                    .append("\n")
                                    .append(event.occurred_at == null
                                            ? ""
                                            : event.occurred_at)
                                    .append("\n\n");
                        }
                        content.setText(builder.toString());
                    }
                });
            } catch (Exception exception) {
                runOnUiThread(() -> {
                    progress.setVisibility(View.GONE);
                    empty.setText(exception.getMessage() == null
                            ? "Timeline tidak dapat dimuat."
                            : exception.getMessage());
                    empty.setVisibility(View.VISIBLE);
                });
            }
        });
    }
}
