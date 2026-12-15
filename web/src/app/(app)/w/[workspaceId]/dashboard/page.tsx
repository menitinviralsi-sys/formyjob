import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { PageHeader } from "@/components/ui/PageHeader";
import { StatePanel } from "@/components/ui/StatePanel";

export const metadata: Metadata = {
  title: "Dashboard",
  description: "Dashboard workspace FormyJob.",
};

type DashboardPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function DashboardPage({ params }: DashboardPageProps) {
  const { workspaceId } = await params;

  return (
    <Stack spacing={3}>
      <PageHeader
        eyebrow="Workspace"
        title="Dashboard"
        description="Ringkasan pekerjaan, tugas, dan tindak lanjut akan tampil di sini setelah autentikasi dan API terhubung."
        badge={
          <Chip label="Placeholder" color="warning" variant="outlined" />
        }
      />

      <StatePanel
        variant="empty"
        title="Dashboard belum terhubung"
        description="Fase 1 belum memuat data workspace. Tidak ada angka, pekerjaan, atau aktivitas contoh yang ditampilkan."
        action={
          <Chip
            label="Menunggu integrasi Phase 2"
            color="primary"
            variant="outlined"
          />
        }
      />

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", md: "1fr 1fr" },
          gap: 2.5,
        }}
      >
        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="overline" color="text.secondary">
              Konteks workspace
            </Typography>
            <Typography variant="h6" sx={{ mt: 0.5 }}>
              ID dari URL
            </Typography>
            <Typography
              component="code"
              sx={{
                display: "block",
                mt: 1.5,
                p: 1.5,
                borderRadius: 1.5,
                backgroundColor: "background.default",
                fontFamily:
                  'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace',
                fontSize: 13,
                wordBreak: "break-all",
              }}
            >
              {workspaceId}
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>
              Nilai ini berasal dari route, bukan dari API. Validasi workspace
              dan otorisasi tetap menjadi tanggung jawab backend.
            </Typography>
          </CardContent>
        </Card>

        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="overline" color="text.secondary">
              Rencana isi dashboard
            </Typography>
            <Typography variant="h6" sx={{ mt: 0.5 }}>
              Ringkasan yang akan tersedia
            </Typography>
          <Stack direction="row" sx={{ flexWrap: "wrap", gap: 1, mt: 2 }}>
              <Chip label="Pekerjaan aktif" variant="outlined" />
              <Chip label="Tugas mendatang" variant="outlined" />
              <Chip label="Tindak lanjut" variant="outlined" />
              <Chip label="Status sinkronisasi" variant="outlined" />
            </Stack>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
              Dashboard agregat memerlukan kontrak API dan strategi data yang
              disetujui. Fase ini tidak mengarang metrik atau data contoh.
            </Typography>
          </CardContent>
        </Card>
      </Box>
    </Stack>
  );
}
