import Box from "@mui/material/Box";

import { LinkButton } from "@/components/ui/LinkButton";
import { StatePanel } from "@/components/ui/StatePanel";

export default function NotFoundPage() {
  return (
    <Box
      sx={{
        minHeight: "100dvh",
        display: "grid",
        placeItems: "center",
        p: 3,
      }}
    >
      <Box sx={{ width: "100%", maxWidth: 560 }}>
        <StatePanel
          variant="empty"
          title="Halaman tidak ditemukan"
          description="Alamat yang Anda buka belum tersedia pada fondasi web FormyJob."
          minHeight={320}
          action={
            <LinkButton href="/" variant="contained">
              Kembali ke beranda
            </LinkButton>
          }
        />
      </Box>
    </Box>
  );
}
