# PHASE R03C.4 — Screen-Reader Manual Verification Guide

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | R03C.4 — Technical QA Closure |
| Date | 2026-12-07 |
| Target | `brand/formyjob/local-preview/R03C3/` |
| Page | `http://127.0.0.1:8765/` (loopback only) |
| Screen reader available | Windows Narrator `10.0.26100.8972` |
| Screen reader installed but absent | NVDA — not installed |
| Current verification status | **NOT TESTED — MANUAL RUN REQUIRED** |
| Publication | **NOT AUTHORIZED** |

This guide prepares a manual screen-reader check. Reading this guide, inspecting the accessibility
tree, or reviewing the HTML is **not** screen-reader evidence. Only the actual spoken output heard
and recorded by a tester counts. Do not change the page, install software, or publish anything while
performing this check.

## 1. Purpose and limits

The browser accessibility tree already shows a named navigation landmark, named regions, one level-1
heading, level-2 headings, and named links and buttons. That is structural evidence only. It does not
prove that Narrator announces the page correctly or that the Indonesian language is pronounced
usefully. This manual run exists to verify the actual announcements.

This guide does not authorize:

- editing HTML, CSS, JavaScript, SVG, PNG, or any protected file;
- installing NVDA, Firefox, WebKit, axe, or any extension;
- uploading recordings or screenshots externally;
- deployment, publication, DNS/TLS, or hosting changes.

## 2. Prerequisites

1. Use the existing local page or start a loopback-only preview from the page directory:

   ```powershell
   cd C:\Project\TUNTAS\brand\formyjob\local-preview\R03C3
   python -m http.server 8765 --bind 127.0.0.1
   ```

   If `http://127.0.0.1:8765/` already opens, a preview listener may already be running. Do not bind
   to `0.0.0.0`, a LAN address, or a public interface. Stop only a server that you started yourself.

2. Open `http://127.0.0.1:8765/` in an installed browser. Chrome or Edge is acceptable for this
   manual check; note which one you used.
3. Confirm the browser zoom is 100% for the first pass. The prior R03C.3.2 200% zoom result is
   preserved separately and is not replaced by this guide.
4. Use a headset or speakers. Keep the room quiet enough to distinguish announcements.
5. Start Narrator with **Windows logo key + Ctrl + Enter**. Stop it the same way when finished.
6. If an Indonesian voice is installed, select it for the page language. If not, record which voice
   was used and treat pronunciation findings as voice-dependent.
7. Open Narrator's command list with **Caps Lock + F1** if you need the exact heading or landmark
   navigation keys for this Narrator version.

## 3. Test sequence

Perform the tests in order. For each row, record **PASS**, **FAIL**, or **NOT TESTED** and paste the
actual spoken words you heard. Do not paraphrase a failure into a pass.

### SR-01 — Page title announcement

1. Reload the page with **Ctrl + R**.
2. Listen for the page title while the page loads, or move to the top of the page and read the title.
3. Expected title text:

   ```text
   FormyJob: Platform Pengelolaan Pekerjaan dan Proyek
   ```

4. Record whether the full title was announced, whether it was cut off, and whether the browser name
   was appended.

### SR-02 — Main landmark

1. Use Narrator's landmark navigation to move through the page landmarks.
2. Expected order includes banner/header, navigation, main content, and footer/content information.
3. Confirm that a **main** landmark is announced and that entering it reaches the hero content.
4. Record the exact landmark announcement.

### SR-03 — Navigation landmark

1. At desktop width (for example 1280 px), move to the navigation landmark.
2. Expected accessible name: `Navigasi utama`.
3. Confirm the six links are reachable: Beranda, Pekerjaan, Ruang Kerja, Cara Kerja, Prinsip, Status
   Pengembangan.
4. Record whether the landmark name and each link name are spoken correctly.

### SR-04 — Heading structure

1. Use Narrator's heading navigation from the top of the page.
2. Expected structure: one level-1 heading, then level-2 headings; no level jump that skips a level.
3. Expected level-1 heading:

   ```text
   Organize Work. Move Forward Together.
   ```

4. Expected level-2 headings, in reading order:

   ```text
   Pekerjaan, proyek, tugas, dan tindak lanjut dalam satu alur terorganisasi
   Menjaga konteks pekerjaan tetap jelas
   Dari Pekerjaan ke langkah berikutnya
   Ruang kerja pribadi
   Ruang kerja tim
   Kelola Pekerjaan sebagai konteks utama
   Uraikan Pekerjaan menjadi Tugas
   Catat Tindak Lanjut
   Tetap menata pekerjaan saat koneksi terbatas
   Sinkronisasi dengan pemeriksaan akses dan revisi
   Alur kerja yang saling terhubung
   Untuk individu dan tim
   FormyJob masih dikembangkan
   Prinsip dalam pengembangan
   Kenali langkah berikutnya
   FormyJob
   ```

5. Record the first announcement, whether heading levels are announced, and any heading that is
   skipped or read out of order.

### SR-05 — Link and button accessible names

1. Tab through the page and listen to each focusable element.
2. Expected names and destinations:

   | Element | Expected accessible name | Expected destination/behavior |
   |---|---|---|
   | Skip link | `Lewati ke konten utama` | `#konten-utama` |
   | Brand | `FormyJob` | `#beranda` |
   | Nav links | Beranda, Pekerjaan, Ruang Kerja, Cara Kerja, Prinsip, Status Pengembangan | Six in-page sections |
   | Hero action | `Jelajahi alur kerja` | `#cara-kerja` |
   | Text link | `Lihat cara kerja` | `#cara-kerja` |
   | Text link | `Kembali ke ringkasan alur` | `#beranda` |
   | Closing action | `Lihat cara kerja` | `#cara-kerja` |

3. At mobile width (390 px), confirm the menu button is announced as `Buka navigasi utama` when
   collapsed and `Tutup navigasi utama` when expanded.
4. Record any unlabeled, duplicated, or misleading name.

### SR-06 — Skip link

1. Reload the page and press **Tab** once.
2. Expected: the skip link receives focus and is announced as `Lewati ke konten utama`.
3. Press **Enter**.
4. Expected: focus moves to the main content and the next announcement is the hero heading or main
   landmark, not the navigation links.
5. Record whether the skip link was announced and whether activation moved focus as expected.

### SR-07 — Mobile navigation and Escape focus return

1. Narrow the browser to a mobile width, for example 390 px. If using Narrator without a mouse,
   confirm the menu button is reachable before the hidden menu links.
2. Tab to `Buka navigasi utama` and press **Enter**.
3. Expected: the menu expands; its six links become reachable; the button is announced as
   `Tutup navigasi utama` and reports expanded state.
4. Repeat with **Space** if desired. Both Enter and Space should activate the button.
5. Press **Escape** while the menu is open.
6. Expected: the menu collapses and focus returns to the menu button, which is announced as
   `Buka navigasi utama`.
7. Record the exact announcements and whether focus returned.

### SR-08 — Development-status announcement

1. Navigate to the heading `FormyJob masih dikembangkan`.
2. Read the following paragraph.
3. Expected content includes the statement that the page is static information and
   `bukan aplikasi untuk masuk atau mendaftar`.
4. Confirm that the development status is announced as content, not as a login or registration
   prompt, and that no password field or submit button is announced.
5. Record the exact paragraph announcement.

### SR-09 — Language pronunciation

1. With the Indonesian voice selected, read the hero heading, one body paragraph, and the footer
   tagline.
2. Expected: Indonesian words are pronounced using the page language (`lang="id"`); the English
   tagline remains understandable.
3. If only a non-Indonesian voice is installed, record that limitation and do not mark pronunciation
   as a page failure solely because of the voice pack.

## 4. Result record

| Test | Status | Actual announcement / observation | Tester note |
|---|---|---|---|
| SR-01 Page title | | | |
| SR-02 Main landmark | | | |
| SR-03 Navigation landmark | | | |
| SR-04 Heading structure | | | |
| SR-05 Link and button names | | | |
| SR-06 Skip link | | | |
| SR-07 Mobile navigation and Escape | | | |
| SR-08 Development status | | | |
| SR-09 Language pronunciation | | | |

### Session details

| Field | Entry |
|---|---|
| Tester | |
| Date and time | |
| Browser and version | |
| Screen reader and version | |
| Voice used | |
| Viewport/zoom | |
| Server started by tester (yes/no) | |
| Server stopped after test (yes/no) | |
| Overall result | PASS / FAIL / NOT TESTED |
| Confirmed defects | |
| Non-blocking observations | |

## 5. How to interpret the result

- **PASS** only if the tested announcement was actually heard and matched the expected behavior.
- **FAIL** if an announcement was missing, misleading, duplicated, or focus did not move as expected.
  Record the exact words heard and the step that failed.
- **NOT TESTED** if the test was not performed, the screen reader could not start, or the output could
  not be heard or verified.
- A browser accessibility-tree snapshot is not a substitute for any row in this table.

If a failure is found, do not edit the page during R03C.4. Record the finding and request a separate
authorized correction phase.

## 6. Safety and closure

After the manual run:

- Stop Narrator with **Windows logo key + Ctrl + Enter**.
- If you started the Python preview server, stop it with **Ctrl + C** in that terminal.
- Do not stage, commit, push, deploy, or publish anything.
- Add the completed result record to the project only through a separately authorized documentation
  action.

## 7. References

- [R03C.4 remaining validation checklist](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md)
- [R03C.4 technical QA closure report](PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md)
- [R03C.4 evidence manifest](PHASE_R03C4_EVIDENCE_MANIFEST.md)
- [R03C.3.2 QA verification report](local-preview/R03C3/R03C3_2_QA_VERIFICATION_REPORT.md)
