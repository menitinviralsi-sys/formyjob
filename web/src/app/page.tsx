import EventNoteOutlinedIcon from "@mui/icons-material/EventNoteOutlined";
import TaskAltOutlinedIcon from "@mui/icons-material/TaskAltOutlined";
import WorkOutlineRoundedIcon from "@mui/icons-material/WorkOutlineRounded";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Container from "@mui/material/Container";
import Divider from "@mui/material/Divider";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { FormyJobLogo } from "@/components/brand/FormyJobLogo";
import { DownloadApkButton } from "@/components/download/DownloadApkButton";
import { LinkButton } from "@/components/ui/LinkButton";
import {
  formatAndroidFileSize,
  formatAndroidReleaseDate,
  getAndroidReleaseStatusLabel,
} from "@/lib/download/android-apk";
import { getActiveAndroidRelease } from "@/lib/download/android-release";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  alternates: {
    canonical: "/",
  },
};

const foundations = [
  "Next.js App Router",
  "TypeScript strict",
  "MUI theme terpusat",
  "App shell responsif",
];

const features = [
  {
    title: "Pekerjaan",
    description:
      "Catat pekerjaan, prioritas, pemilik, tenggat waktu, dan riwayat aktivitas dalam satu konteks.",
    icon: WorkOutlineRoundedIcon,
  },
  {
    title: "Tugas",
    description:
      "Pecah pekerjaan menjadi tugas yang dapat dipantau status dan penanggung jawabnya.",
    icon: TaskAltOutlinedIcon,
  },
  {
    title: "Tindak lanjut",
    description:
      "Jaga pekerjaan tetap bergerak melalui tindak lanjut yang terjadwal dan terdokumentasi.",
    icon: EventNoteOutlinedIcon,
  },
];

export default async function HomePage() {
  const releaseState = await getActiveAndroidRelease();
  const release =
    releaseState.status === "available" ? releaseState.release : null;
  const releaseStatusLabel = getAndroidReleaseStatusLabel(releaseState);
  const releaseSummary = release
    ? `Status rilis Android: ${releaseStatusLabel} · Versi ${release.versionName} (kode ${release.versionCode}) · ${formatAndroidFileSize(release.fileSize)} · ${formatAndroidReleaseDate(release.publishedAt)}. Tombol download mengarah ke berkas APK rilis aktif.`
    : releaseState.status === "error"
      ? "Status rilis Android: Belum tersedia. Metadata rilis belum dapat dimuat saat ini."
      : "Status rilis Android: Belum tersedia. Tombol download akan aktif setelah rilis APK dipublikasikan.";

  return (
    <Box component="main">
      <Box
        sx={{
          position: "relative",
          overflow: "hidden",
          color: "#FFFFFF",
          backgroundColor: "#082B65",
          backgroundImage:
            "radial-gradient(circle at 85% 15%, rgba(21, 94, 239, 0.55), transparent 32%), radial-gradient(circle at 10% 100%, rgba(21, 94, 239, 0.22), transparent 36%)",
        }}
      >
        <Container maxWidth="lg" sx={{ position: "relative", py: { xs: 6, md: 9 } }}>
          <Stack
            direction={{ xs: "column", md: "row" }}
            spacing={{ xs: 5, md: 6 }}
            sx={{
              justifyContent: "space-between",
              alignItems: { xs: "flex-start", md: "center" },
            }}
          >
            <Box sx={{ maxWidth: 700 }}>
              <Chip
                label="PREVIEW"
                size="small"
                sx={{
                  color: "#DBEAFE",
                  borderColor: "rgba(255,255,255,0.24)",
                  backgroundColor: "rgba(255,255,255,0.08)",
                }}
                variant="outlined"
              />
              <Box component="header" sx={{ mt: 3 }}>
                <FormyJobLogo variant="dark" width={220} />
              </Box>
              <Typography
                variant="h2"
                component="h1"
                sx={{
                  mt: 4,
                  maxWidth: 640,
                  fontSize: { xs: "2.35rem", sm: "3rem", md: "3.6rem" },
                }}
              >
                Atur pekerjaan. Jaga tindak lanjut.
              </Typography>
              <Typography
                sx={{
                  mt: 2.5,
                  maxWidth: 620,
                  color: "rgba(255,255,255,0.78)",
                  fontSize: { xs: "1rem", sm: "1.1rem" },
                }}
              >
                FormyJob mengelola pekerjaan, tugas, tindak lanjut, dan
                workspace untuk individu maupun tim.
              </Typography>
              <Stack
                direction={{ xs: "column", sm: "row" }}
                spacing={1.5}
                useFlexGap
                sx={{
                  mt: 4,
                  flexWrap: "wrap",
                  alignItems: { xs: "stretch", sm: "center" },
                }}
              >
                <DownloadApkButton
                  href={release?.downloadUrl}
                  variant="contained"
                  size="large"
                />
                <LinkButton
                  href="/download"
                  variant="outlined"
                  size="large"
                  sx={{
                    color: "#FFFFFF",
                    borderColor: "rgba(255,255,255,0.42)",
                    "&:hover": {
                      borderColor: "#FFFFFF",
                      backgroundColor: "rgba(255,255,255,0.06)",
                    },
                  }}
                >
                  Informasi unduhan
                </LinkButton>
              </Stack>
              <Typography
                variant="body2"
                sx={{
                  mt: 2,
                  maxWidth: 640,
                  color: "rgba(255,255,255,0.74)",
                }}
              >
                {releaseSummary}
              </Typography>
              <Stack
                direction={{ xs: "column", sm: "row" }}
                spacing={1}
                sx={{ mt: 2.5 }}
              >
                <LinkButton
                  href="/login"
                  variant="text"
                  size="large"
                  sx={{
                    color: "#FFFFFF",
                    "&:hover": { backgroundColor: "rgba(255,255,255,0.08)" },
                  }}
                >
                  Masuk
                </LinkButton>
                <LinkButton
                  href="/register"
                  variant="text"
                  size="large"
                  sx={{
                    color: "#FFFFFF",
                    "&:hover": { backgroundColor: "rgba(255,255,255,0.08)" },
                  }}
                >
                  Daftar
                </LinkButton>
              </Stack>
            </Box>

            <Card
              sx={{
                width: { xs: "100%", md: 360 },
                color: "#FFFFFF",
                borderColor: "rgba(255,255,255,0.16)",
                backgroundColor: "rgba(255,255,255,0.08)",
                backdropFilter: "blur(8px)",
              }}
            >
              <CardContent sx={{ p: 3 }}>
                <Typography
                  variant="overline"
                  sx={{ color: "rgba(255,255,255,0.62)" }}
                >
                  Status fondasi
                </Typography>
                <Typography variant="h6" sx={{ mt: 0.5 }}>
                  Kerangka web siap dikembangkan
                </Typography>
                <Stack spacing={1.25} sx={{ mt: 2 }}>
                  {foundations.map((item) => (
                    <Stack
                      key={item}
                      direction="row"
                      spacing={1}
                      sx={{ alignItems: "center" }}
                    >
                      <Box
                        sx={{
                          width: 7,
                          height: 7,
                          borderRadius: "50%",
                          backgroundColor: "#16A34A",
                        }}
                      />
                      <Typography
                        variant="body2"
                        sx={{ color: "rgba(255,255,255,0.82)" }}
                      >
                        {item}
                      </Typography>
                    </Stack>
                  ))}
                </Stack>
                <Divider
                  sx={{ my: 2.5, borderColor: "rgba(255,255,255,0.14)" }}
                />
                <Typography
                  variant="caption"
                  sx={{ color: "rgba(255,255,255,0.62)" }}
                >
                  Autentikasi dan data API belum diaktifkan pada mode PREVIEW ini.
                </Typography>
              </CardContent>
            </Card>
          </Stack>
        </Container>
      </Box>

      <Container maxWidth="lg" sx={{ py: { xs: 6, md: 8 } }}>
        <Alert severity="info" variant="outlined" sx={{ mb: 5 }}>
          Mode PREVIEW: autentikasi dan integrasi API produksi belum diaktifkan.
          Halaman Masuk, Daftar, dan data workspace masih berupa placeholder;
          tidak ada data yang dikirim atau disimpan ke server.
        </Alert>

        <Typography variant="h4" component="h2">
          Fondasi untuk alur kerja yang terstruktur
        </Typography>
        <Typography color="text.secondary" sx={{ mt: 1, maxWidth: 720 }}>
          Antarmuka disusun mengikuti hierarki pekerjaan, tugas, dan tindak
          lanjut yang sudah menjadi dasar aplikasi FormyJob.
        </Typography>

        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: { xs: "1fr", md: "repeat(3, 1fr)" },
            gap: 2.5,
            mt: 3.5,
          }}
        >
          {features.map((feature) => {
            const Icon = feature.icon;

            return (
              <Card key={feature.title}>
                <CardContent sx={{ p: 3 }}>
                  <Box
                    sx={{
                      width: 48,
                      height: 48,
                      borderRadius: 2,
                      display: "grid",
                      placeItems: "center",
                      color: "primary.main",
                      backgroundColor: "rgba(21, 94, 239, 0.08)",
                    }}
                  >
                    <Icon aria-hidden="true" />
                  </Box>
                  <Typography variant="h6" sx={{ mt: 2 }}>
                    {feature.title}
                  </Typography>
                  <Typography color="text.secondary" sx={{ mt: 1 }}>
                    {feature.description}
                  </Typography>
                  <Chip
                    label="Menyusul"
                    size="small"
                    variant="outlined"
                    sx={{ mt: 2.5 }}
                  />
                </CardContent>
              </Card>
            );
          })}
        </Box>
      </Container>

      <Box component="footer" sx={{ borderTop: 1, borderColor: "divider", py: 3 }}>
        <Container maxWidth="lg">
          <Stack
            direction={{ xs: "column", sm: "row" }}
            spacing={1}
            sx={{ justifyContent: "space-between" }}
          >
            <Typography variant="caption" color="text.secondary">
              © 2026 FormyJob
            </Typography>
            <Typography variant="caption" color="text.secondary">
              FormyJob Web · PREVIEW
            </Typography>
          </Stack>
        </Container>
      </Box>
    </Box>
  );
}
