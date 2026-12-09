# FormyJob Android Adaptive Icon Specification

## Canvas

- Canvas: 108 dp x 108 dp.
- Foreground artwork: keep the main mark within approximately 66 dp x 66 dp central safe area.
- Background: `#0B1F3A`.
- Foreground: white, blue `#2F6FED`, cyan `#35C6B5`, and light blue `#78A4FF`.
- Monochrome: use a single dark/neutral foreground with white internal separation.

## Density Preview

| Density | Foreground PNG |
|---|---|
| mdpi | 48 px |
| hdpi | 72 px |
| xhdpi | 96 px |
| xxhdpi | 144 px |
| xxxhdpi | 192 px |

The generated PNGs are proposal assets only. They are not copied into
`android/app/src/main/res/` and do not change application resources.

## Proposed Adaptive XML

```xml
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/formyjob_adaptive_background" />
    <foreground android:drawable="@drawable/ic_formyjob_foreground" />
    <monochrome android:drawable="@drawable/ic_formyjob_monochrome" />
</adaptive-icon>
```

This XML is documentation only. It has not been added to the Android project.
