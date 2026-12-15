"use client";

import Button from "@mui/material/Button";
import Box from "@mui/material/Box";

import { StatePanel } from "@/components/ui/StatePanel";

type ErrorPageProps = {
  error: Error & { digest?: string };
  reset: () => void;
};

export default function ErrorPage({ reset }: ErrorPageProps) {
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
          variant="error"
          title="Halaman tidak dapat dimuat"
          description="Terjadi kesalahan saat menyiapkan antarmuka. Coba muat ulang halaman."
          minHeight={320}
          action={
            <Button variant="contained" onClick={() => reset()}>
              Coba lagi
            </Button>
          }
        />
      </Box>
    </Box>
  );
}
