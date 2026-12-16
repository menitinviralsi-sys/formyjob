import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { AppLink } from "@/components/ui/AppLink";
import { PlaceholderPanel } from "@/components/ui/PlaceholderPanel";

export const metadata: Metadata = {
  title: "Masuk",
  description: "Halaman masuk FormyJob.",
  alternates: {
    canonical: "/login",
  },
};

export default function LoginPage() {
  return (
    <PlaceholderPanel
      title="Masuk ke FormyJob"
      description="Halaman autentikasi akan dihubungkan ke API FormyJob setelah kontrak sesi dan BFF diverifikasi pada fase berikutnya."
      note="Autentikasi belum diaktifkan. Tidak ada form atau tombol login palsu pada halaman ini."
    >
      <Stack spacing={1.5}>
        <Typography variant="subtitle2">Rencana integrasi</Typography>
        <Stack direction="row" sx={{ flexWrap: "wrap", gap: 1 }}>
          <Chip label="Login email/password" variant="outlined" />
          <Chip label="Refresh sesi aman" variant="outlined" />
          <Chip label="Logout" variant="outlined" />
        </Stack>
        <Typography variant="body2" color="text.secondary">
          Belum punya akun?{" "}
          <AppLink href="/register" sx={{ fontWeight: 600 }}>
            Lihat halaman registrasi
          </AppLink>
          .
        </Typography>
      </Stack>
    </PlaceholderPanel>
  );
}
