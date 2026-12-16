import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { AppLink } from "@/components/ui/AppLink";
import { PlaceholderPanel } from "@/components/ui/PlaceholderPanel";

export const metadata: Metadata = {
  title: "Daftar",
  description: "Halaman registrasi FormyJob.",
  alternates: {
    canonical: "/register",
  },
};

export default function RegisterPage() {
  return (
    <PlaceholderPanel
      title="Buat akun FormyJob"
      description="Alur registrasi akan memakai OTP email dan pembuatan akun melalui API FormyJob setelah integrasi diaktifkan."
      note="Registrasi belum diaktifkan. OTP, password, dan data akun belum diproses oleh website."
    >
      <Stack spacing={1.5}>
        <Typography variant="subtitle2">Rencana alur registrasi</Typography>
        <Stack direction="row" sx={{ flexWrap: "wrap", gap: 1 }}>
          <Chip label="Verifikasi email + OTP" variant="outlined" />
          <Chip label="Password minimal 12 karakter" variant="outlined" />
          <Chip label="Akun Personal Workspace" variant="outlined" />
        </Stack>
        <Typography variant="body2" color="text.secondary">
          Sudah punya akun?{" "}
          <AppLink href="/login" sx={{ fontWeight: 600 }}>
            Lihat halaman masuk
          </AppLink>
          .
        </Typography>
      </Stack>
    </PlaceholderPanel>
  );
}
