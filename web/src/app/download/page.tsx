import ArrowBackRoundedIcon from "@mui/icons-material/ArrowBackRounded";
import CheckCircleOutlineRoundedIcon from "@mui/icons-material/CheckCircleOutlineRounded";
import InfoOutlinedIcon from "@mui/icons-material/InfoOutlined";
import WarningAmberRoundedIcon from "@mui/icons-material/WarningAmberRounded";
import Alert from "@mui/material/Alert";
import AlertTitle from "@mui/material/AlertTitle";
import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Container from "@mui/material/Container";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { FormyJobLogo } from "@/components/brand/FormyJobLogo";
import { DownloadApkButton } from "@/components/download/DownloadApkButton";
import { LinkButton } from "@/components/ui/LinkButton";
import {
  ANDROID_APP_NAME,
  ANDROID_MIN_SDK,
  ANDROID_MIN_VERSION_NAME,
  ANDROID_PACKAGE_FORMAT,
  ANDROID_PLATFORM,
  formatAndroidFileSize,
  formatAndroidReleaseDate,
  getAndroidReleaseStatusLabel,
} from "@/lib/download/android-apk";
import { getActiveAndroidRelease } from "@/lib/download/android-release";

export const dynamic = "force-dynamic";

const PAGE_TITLE = "Download APK FormyJob Terbaru untuk Android";
const PAGE_DESCRIPTION =
  "Unduh APK FormyJob untuk Android melalui distribusi rilis resmi. Lihat status ketersediaan, versi, ukuran berkas, tanggal rilis, persyaratan minimum Android, cara instalasi, dan peringatan izin.";

const ogImage = {
  url: "/brand/og-image.png",
  width: 1200,
  height: 630,
  alt: "FormyJob — Atur pekerjaan. Jaga tindak lanjut.",
};

export const metadata: Metadata = {
  title: "Download APK Android",
  description: PAGE_DESCRIPTION,
  alternates: {
    canonical: "/download",
  },
  openGraph: {
    title: PAGE_TITLE,
    description: PAGE_DESCRIPTION,
    url: "/download",
    siteName: "FormyJob",
    locale: "id_ID",
    type: "website",
    images: [ogImage],
  },
  twitter: {
    card: "summary_large_image",
    title: PAGE_TITLE,
    description: PAGE_DESCRIPTION,
    images: [ogImage],
  },
};

export default async function DownloadPage() {
  const releaseState = await getActiveAndroidRelease();
  const release =
    releaseState.status === "available" ? releaseState.release : null;
  const statusLabel = getAndroidReleaseStatusLabel(releaseState);

  const minimumAndroidLabel =
    release && release.minSdk !== ANDROID_MIN_SDK
      ? `Android API level ${release.minSdk}+`
      : ANDROID_MIN_VERSION_NAME;

  const appFacts = [
    { label: "Nama aplikasi", value: ANDROID_APP_NAME },
    { label: "Platform", value: ANDROID_PLATFORM },
    { label: "Format", value: ANDROID_PACKAGE_FORMAT },
    { label: "Persyaratan minimum", value: minimumAndroidLabel },
  ] as const;

  const releaseFacts = [
    { label: "Status ketersediaan", value: statusLabel },
    {
      label: "Versi",
      value: release
        ? `${release.versionName} (kode ${release.versionCode})`
        : statusLabel,
    },
    {
      label: "Ukuran file",
      value: release ? formatAndroidFileSize(release.fileSize) : statusLabel,
    },
    {
      label: "Tanggal rilis",
      value: release ? formatAndroidReleaseDate(release.publishedAt) : statusLabel,
    },
  ] as const;

  const installSteps = [
    release
      ? `Ketuk tombol Download APK Terbaru untuk mengunduh berkas ${release.fileName}.`
      : "Ketuk tombol Download APK Terbaru setelah rilis aktif tersedia untuk mengunduh berkas APK.",
    "Jika diminta, izinkan browser atau pengelola file yang kamu gunakan untuk menginstal aplikasi dari sumber ini.",
    `Buka ${release?.fileName ?? "berkas APK"} dari notifikasi atau folder Unduhan.`,
    "Ikuti petunjuk di layar, lalu pilih Instal.",
  ] as const;

  return (
    <Box sx={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <Box
        component="header"
        sx={{
          position: "relative",
          overflow: "hidden",
          color: "#FFFFFF",
          backgroundColor: "#082B65",
          backgroundImage:
            "radial-gradient(circle at 85% 15%, rgba(21, 94, 239, 0.55), transparent 32%), radial-gradient(circle at 10% 100%, rgba(21, 94, 239, 0.22), transparent 36%)",
        }}
      >
        <Container maxWidth="lg" sx={{ py: { xs: 5, md: 8 } }}>
          <Stack spacing={{ xs: 4, md: 5 }}>
            <Stack
              direction="row"
              spacing={2}
              sx={{
                justifyContent: "space-between",
                alignItems: "center",
                flexWrap: "wrap",
              }}
            >
              <FormyJobLogo variant="dark" width={190} />
              <LinkButton
                href="/"
                variant="text"
                size="small"
                startIcon={<ArrowBackRoundedIcon />}
                sx={{
                  color: "#FFFFFF",
                  "&:hover": { backgroundColor: "rgba(255,255,255,0.08)" },
                }}
              >
                Beranda
              </LinkButton>
            </Stack>

            <Box sx={{ maxWidth: 760 }}>
              <Chip
                label="Download Android"
                size="small"
                variant="outlined"
                sx={{
                  color: "#DBEAFE",
                  borderColor: "rgba(255,255,255,0.24)",
                  backgroundColor: "rgba(255,255,255,0.08)",
                }}
              />
              <Typography
                variant="h2"
                component="h1"
                sx={{
                  mt: 3,
                  fontSize: { xs: "2.15rem", sm: "2.75rem", md: "3.25rem" },
                }}
              >
                Download APK FormyJob Terbaru
              </Typography>
              <Typography
                sx={{
                  mt: 2.5,
                  maxWidth: 660,
                  color: "rgba(255,255,255,0.8)",
                  fontSize: { xs: "1rem", sm: "1.1rem" },
                }}
              >
                Unduh {ANDROID_APP_NAME} untuk {ANDROID_PLATFORM} dalam format{" "}
                {ANDROID_PACKAGE_FORMAT} melalui tautan resmi rilis aktif
                FormyJob.
              </Typography>

              <Stack
                direction={{ xs: "column", sm: "row" }}
                spacing={1.5}
                useFlexGap
                sx={{
                  mt: 4,
                  alignItems: { xs: "stretch", sm: "center" },
                  flexWrap: "wrap",
                }}
              >
                <DownloadApkButton
                  href={release?.downloadUrl}
                  variant="contained"
                  size="large"
                />
                <Chip
                  icon={
                    release ? (
                      <CheckCircleOutlineRoundedIcon aria-hidden="true" />
                    ) : (
                      <WarningAmberRoundedIcon aria-hidden="true" />
                    )
                  }
                  label={statusLabel}
                  variant="outlined"
                  sx={{
                    minHeight: 42,
                    color: release ? "#DCFCE7" : "#FFF4E5",
                    borderColor: release
                      ? "rgba(134,239,172,0.7)"
                      : "rgba(255,180,84,0.7)",
                    backgroundColor: release
                      ? "rgba(22,163,74,0.22)"
                      : "rgba(255,149,0,0.16)",
                    "& .MuiChip-icon": {
                      color: release ? "#86EFAC" : "#FFB454",
                    },
                  }}
                />
              </Stack>
              <Typography
                variant="body2"
                sx={{
                  mt: 2.5,
                  maxWidth: 680,
                  color: "rgba(255,255,255,0.72)",
                }}
              >
                {release
                  ? `Tautan mengarah ke berkas ${release.fileName} rilis ${release.versionName} pada penyimpanan rilis resmi FormyJob.`
                  : "Rilis APK aktif belum tersedia untuk diunduh saat ini. Nomor versi, ukuran, dan tanggal rilis tidak ditampilkan sampai metadata rilis terverifikasi tersedia."}
              </Typography>
            </Box>
          </Stack>
        </Container>
      </Box>

      <Box component="main" sx={{ flexGrow: 1, py: { xs: 5, md: 7 } }}>
        <Container maxWidth="lg">
          <Stack spacing={{ xs: 5, md: 7 }}>
            {release ? (
              <Alert
                severity="success"
                variant="outlined"
                sx={{ borderRadius: 2, alignItems: "flex-start" }}
              >
                <AlertTitle>Rilis Android tersedia</AlertTitle>
                Versi {release.versionName} (kode {release.versionCode}) tersedia
                untuk diunduh. Ukuran berkas{" "}
                {formatAndroidFileSize(release.fileSize)}, tanggal rilis{" "}
                {formatAndroidReleaseDate(release.publishedAt)}.
              </Alert>
            ) : releaseState.status === "error" ? (
              <Alert
                severity="warning"
                variant="outlined"
                sx={{ borderRadius: 2, alignItems: "flex-start" }}
              >
                <AlertTitle>Status rilis belum dapat dimuat</AlertTitle>
                Rilis APK belum tersedia untuk diunduh saat ini. Coba muat ulang
                halaman beberapa saat lagi.
              </Alert>
            ) : (
              <Alert
                severity="warning"
                variant="outlined"
                sx={{ borderRadius: 2, alignItems: "flex-start" }}
              >
                <AlertTitle>Rilis APK belum tersedia</AlertTitle>
                Belum tersedia rilis APK aktif untuk diunduh saat ini. Tombol
                Download APK Terbaru dinonaktifkan sampai rilis dipublikasikan
                dan terverifikasi. Nomor versi, ukuran, dan tanggal rilis tidak
                ditampilkan.
              </Alert>
            )}

            <Box component="section" aria-labelledby="release-info-heading">
              <Typography
                variant="h5"
                component="h2"
                id="release-info-heading"
              >
                Informasi rilis Android
              </Typography>
              <Box
                sx={{
                  display: "grid",
                  gridTemplateColumns: {
                    xs: "1fr",
                    sm: "repeat(2, 1fr)",
                    md: "repeat(4, 1fr)",
                  },
                  gap: 2,
                  mt: 2.5,
                }}
              >
                {releaseFacts.map((fact) => (
                  <Card key={fact.label}>
                    <CardContent sx={{ p: 2.5 }}>
                      <Typography variant="overline" color="text.secondary">
                        {fact.label}
                      </Typography>
                      <Typography variant="h6" sx={{ mt: 0.5 }}>
                        {fact.value}
                      </Typography>
                    </CardContent>
                  </Card>
                ))}
              </Box>
              {release?.releaseNotes ? (
                <Typography
                  variant="body2"
                  color="text.secondary"
                  sx={{ mt: 2, whiteSpace: "pre-line" }}
                >
                  Catatan rilis: {release.releaseNotes}
                </Typography>
              ) : null}
            </Box>

            <Box component="section" aria-labelledby="download-facts-heading">
              <Typography
                variant="h5"
                component="h2"
                id="download-facts-heading"
              >
                Informasi aplikasi
              </Typography>
              <Box
                sx={{
                  display: "grid",
                  gridTemplateColumns: {
                    xs: "1fr",
                    sm: "repeat(2, 1fr)",
                    md: "repeat(4, 1fr)",
                  },
                  gap: 2,
                  mt: 2.5,
                }}
              >
                {appFacts.map((fact) => (
                  <Card key={fact.label}>
                    <CardContent sx={{ p: 2.5 }}>
                      <Typography variant="overline" color="text.secondary">
                        {fact.label}
                      </Typography>
                      <Typography variant="h6" sx={{ mt: 0.5 }}>
                        {fact.value}
                      </Typography>
                    </CardContent>
                  </Card>
                ))}
              </Box>
              <Typography
                variant="body2"
                color="text.secondary"
                sx={{ mt: 2 }}
              >
                Persyaratan minimum mengikuti konfigurasi minSdk aplikasi Android
                (API level {release?.minSdk ?? ANDROID_MIN_SDK}). Halaman ini
                tidak menjamin kompatibilitas perangkat tertentu.
              </Typography>
            </Box>

            <Box
              component="section"
              aria-labelledby="download-install-heading"
              sx={{
                display: "grid",
                gridTemplateColumns: {
                  xs: "1fr",
                  lg: "minmax(0, 1.05fr) minmax(0, 0.95fr)",
                },
                gap: 3,
                alignItems: "start",
              }}
            >
              <Card>
                <CardContent sx={{ p: { xs: 2.5, sm: 3.5 } }}>
                  <Stack direction="row" spacing={1.5} sx={{ alignItems: "center" }}>
                    <Box
                      sx={{
                        width: 44,
                        height: 44,
                        borderRadius: 2,
                        display: "grid",
                        placeItems: "center",
                        flexShrink: 0,
                        color: "primary.main",
                        backgroundColor: "rgba(21, 94, 239, 0.08)",
                      }}
                    >
                      <CheckCircleOutlineRoundedIcon aria-hidden="true" />
                    </Box>
                    <Typography
                      variant="h5"
                      component="h2"
                      id="download-install-heading"
                    >
                      Cara instalasi
                    </Typography>
                  </Stack>
                  <Box
                    component="ol"
                    sx={{
                      m: 0,
                      mt: 3,
                      pl: 3,
                      display: "flex",
                      flexDirection: "column",
                      gap: 1.75,
                      "& li::marker": {
                        fontWeight: 700,
                        color: "primary.main",
                      },
                    }}
                  >
                    {installSteps.map((step) => (
                      <Typography key={step} component="li" sx={{ pl: 0.5 }}>
                        {step}
                      </Typography>
                    ))}
                  </Box>
                </CardContent>
              </Card>

              <Stack spacing={3}>
                <Card>
                  <CardContent sx={{ p: { xs: 2.5, sm: 3.5 } }}>
                    <Stack direction="row" spacing={1.5} sx={{ alignItems: "center" }}>
                      <Box
                        sx={{
                          width: 44,
                          height: 44,
                          borderRadius: 2,
                          display: "grid",
                          placeItems: "center",
                          flexShrink: 0,
                          color: "primary.main",
                          backgroundColor: "rgba(21, 94, 239, 0.08)",
                        }}
                      >
                        <InfoOutlinedIcon aria-hidden="true" />
                      </Box>
                      <Typography variant="h5" component="h2">
                        Tautan unduhan resmi
                      </Typography>
                    </Stack>
                    <Typography color="text.secondary" sx={{ mt: 2 }}>
                      {release
                        ? `Tautan ini menunjuk ke berkas ${release.fileName} untuk rilis ${release.versionName} pada penyimpanan rilis resmi FormyJob.`
                        : "Tautan unduhan akan tampil di sini setelah rilis APK aktif tersedia."}
                    </Typography>
                    <Box
                      sx={{
                        mt: 2.5,
                        p: 1.75,
                        borderRadius: 2,
                        border: 1,
                        borderColor: "divider",
                        backgroundColor: "background.default",
                      }}
                    >
                      {release ? (
                        <Typography
                          component="a"
                          href={release.downloadUrl}
                          variant="body2"
                          sx={{
                            display: "block",
                            color: "primary.main",
                            fontWeight: 600,
                            overflowWrap: "anywhere",
                            wordBreak: "break-word",
                          }}
                        >
                          {release.downloadUrl}
                        </Typography>
                      ) : (
                        <Typography variant="body2" color="text.secondary">
                          {statusLabel}
                        </Typography>
                      )}
                    </Box>
                    <Box sx={{ mt: 2.5 }}>
                      <DownloadApkButton
                        href={release?.downloadUrl}
                        variant="contained"
                        size="large"
                        sx={{ width: { xs: "100%", sm: "auto" } }}
                      />
                    </Box>
                    <Typography
                      variant="caption"
                      color="text.secondary"
                      component="p"
                      sx={{ mt: 1.5 }}
                    >
                      Tidak memerlukan akun atau login FormyJob. Pengunduhan
                      diarahkan langsung ke berkas APK pada penyimpanan rilis
                      resmi FormyJob.
                    </Typography>
                  </CardContent>
                </Card>

                <Alert
                  severity="warning"
                  variant="outlined"
                  icon={<WarningAmberRoundedIcon aria-hidden="true" />}
                  sx={{ borderRadius: 2, alignItems: "flex-start" }}
                >
                  <AlertTitle>
                    Peringatan izin instalasi dari sumber ini
                  </AlertTitle>
                  Android mungkin meminta izin untuk menginstal aplikasi dari
                  sumber ini, misalnya browser atau pengelola file yang kamu
                  gunakan untuk mengunduh APK. Berikan izin hanya untuk sumber
                  yang kamu percaya, lalu nonaktifkan kembali setelah instalasi
                  selesai bila tidak diperlukan.
                </Alert>
              </Stack>
            </Box>
          </Stack>
        </Container>
      </Box>

      <Box
        component="footer"
        sx={{ borderTop: 1, borderColor: "divider", py: 3 }}
      >
        <Container maxWidth="lg">
          <Stack
            direction={{ xs: "column", sm: "row" }}
            spacing={1}
            sx={{ justifyContent: "space-between" }}
          >
            <Typography variant="caption" color="text.secondary">
              © 2026 {ANDROID_APP_NAME}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Halaman unduhan publik · Status: {statusLabel}
            </Typography>
          </Stack>
        </Container>
      </Box>
    </Box>
  );
}
