# Phase 02D.4.2 UI Fix Report — Android System Bar Insets

Date: 2026-12-01

## Result

Registration and the related navy-header screens now lay out below the system bars. The
Android status bar remains visible with a navy background and white icons. Registration,
invitation acceptance, and the other scrollable forms remain reachable with the keyboard open.

## Technical cause

- The canonical Android project is `android/app`. Its `compileSdk` and `targetSdk` are both 37.
- Android 15 (API 35) was enforcing edge-to-edge for this target. The app had no WindowInsets
  listener, no `setDecorFitsSystemWindows` configuration, and no `fitsSystemWindows` attributes.
- The app content could therefore extend behind the status bar. Setting `statusBarColor` alone
  did not reserve or inset that content area on Android 15.
- The theme used `tuntas_primary_dark` for the status bar, unlike the navy header. Night mode did
  not explicitly set status/navigation icon appearance.
- Registration also had outer layout spacing around the toolbar, and its toolbar title used
  `android:title` instead of the Material Toolbar `app:title` attribute.

The manifest already uses `adjustResize` for Login, Registration, Invitation Acceptance,
Personnel Management, and the editable form screens. The app uses AndroidX Core `1.16.0`.
No status-bar hiding flags or prior inset listeners were found.

## Implementation

`SystemBarInsets.apply(Activity)` is a shared, scoped helper used only by the affected Activities:

1. Enables edge-to-edge with `WindowCompat.setDecorFitsSystemWindows(window, false)`.
2. Uses `ViewCompat.setOnApplyWindowInsetsListener` on `android.R.id.content`.
3. Reads `WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout()`.
4. Captures the content host's original padding once, then applies original padding plus the
   current safe insets on each callback. Repeated callbacks do not accumulate padding.
5. Returns the original insets without consuming them.
6. Sets the status and navigation bar colors to `tuntas_primary` (`#172554`) and requests dark
   system-bar appearances be disabled so the icons remain light.

Navigation-bar and cutout insets are applied dynamically. Keyboard handling remains with the
existing `adjustResize` behavior and scrollable layouts; no guessed IME or system-bar dimensions
were added. Registration and Invitation Acceptance now have full-width navy toolbars at the top
of their scroll content, with their form content below. Toolbar title attributes were corrected
to `app:title` / `app:titleTextColor`.

The helper is applied to Login, Registration, Invitation Acceptance, Personnel Management
(including the SUPER_ADMIN/SPV personnel flow), Main (including the organization creation dialog),
and all Matter, Task, and FollowUp Activities with custom navy headers.

## Files changed

### Java

- `android/app/src/main/java/id/mfahmifauzy/tuntas/core/ui/SystemBarInsets.java`
- `MainActivity.java`
- `feature/auth/LoginActivity.java`
- `feature/auth/RegistrationActivity.java`
- `feature/auth/InvitationAcceptanceActivity.java`
- `feature/personnel/PersonnelManagementActivity.java`
- `feature/matter/MatterCreateActivity.java`
- `feature/matter/MatterDetailActivity.java`
- `feature/matter/MatterEditActivity.java`
- `feature/matter/MatterTimelineActivity.java`
- `feature/task/TaskCreateActivity.java`
- `feature/task/TaskDetailActivity.java`
- `feature/task/TaskEditActivity.java`
- `feature/followup/FollowUpCreateActivity.java`
- `feature/followup/FollowUpDetailActivity.java`
- `feature/followup/FollowUpEditActivity.java`

### XML and theme

- `activity_registration.xml`
- `activity_invitation_acceptance.xml`
- `activity_main.xml`
- `activity_personnel_management.xml`
- `activity_matter_create.xml`, `activity_matter_detail.xml`, `activity_matter_edit.xml`,
  `activity_matter_timeline.xml`
- `activity_task_create.xml`, `activity_task_detail.xml`, `activity_task_edit.xml`
- `activity_follow_up_create.xml`, `activity_follow_up_detail.xml`, `activity_follow_up_edit.xml`
- `res/values/themes.xml`
- `res/values-night/themes.xml`

No backend, database, OTP, role, package, dependency, or target SDK changes were made.

## Verification

| Command | Result |
|---|---|
| `gradlew.bat test` | PASS — 26 unit tests |
| `gradlew.bat clean test` | PASS — 26 unit tests |
| `gradlew.bat assembleDebug` | PASS |
| `gradlew.bat connectedDebugAndroidTest` | PASS — 15 tests, 0 failures on TECNO KM7 / Android 15 |

On the TECNO KM7, the installed APK was checked in portrait and landscape:

- The status bar remains visible, navy, and legible with white icons.
- Registration's close control and title are below the status-bar inset. Email starts below the
  toolbar; no overlapping or repeated inset padding was observed.
- Email, OTP, Password, and Confirm Password accepted focus on-device. With the numeric keyboard
  open, the form remained scrollable and the Daftar Akun button stayed visible/reachable above
  the keyboard. The three-button navigation area remained visible and did not cover the form.
- Login and Invitation Acceptance showed the same safe top inset and navy system-bar treatment.
- Registration and Invitation Acceptance remained scrollable in landscape; the status/cutout and
  navigation insets followed the landscape orientation.
- No crash was observed during these checks; recent device logs contained no fatal app exception.

The before screenshot is cropped to the upper app UI to omit a personal keyboard autofill
suggestion. The after keyboard screenshot uses the numeric OTP keyboard and contains no entered
user data.

### TECNO KM7 screenshots

**Before (cropped):**

![Registration before the fix](./assets/PHASE_02D_4_2_registration_before.png)

**After (portrait):**

![Registration after the fix](./assets/PHASE_02D_4_2_registration_after.png)

**After with keyboard open:**

![Registration with the OTP keyboard open](./assets/PHASE_02D_4_2_registration_keyboard_after.png)

**Related screens and landscape checks:**

- [Login after](./assets/PHASE_02D_4_2_login_after.png)
- [Invitation Acceptance after](./assets/PHASE_02D_4_2_invitation_after.png)
- [Registration landscape](./assets/PHASE_02D_4_2_registration_landscape.png)
- [Invitation Acceptance landscape](./assets/PHASE_02D_4_2_invitation_landscape.png)

## APK evidence

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: `8,687,513` bytes
- Timestamp: `2026-12-01T14:03:33.1423690+07:00`
- SHA-256: `770EB8D520C179ACF42B172A16068EED1F0020FB46A4944905F073E499B48325`

## Limitations

- No lower-Android-version device was available for a second OS-level comparison.
- TECNO KM7 was using three-button navigation. Gesture navigation was not separately exercised.
- No registration, OTP, or invitation network request was submitted; this was a UI/insets fix only.

Phase 02D.5 was not started.
