import Box from "@mui/material/Box";

import { StatePanel } from "@/components/ui/StatePanel";

export default function LoadingPage() {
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
          variant="loading"
          title="Memuat FormyJob"
          description="Menyiapkan antarmuka dan konteks halaman."
          minHeight={320}
        />
      </Box>
    </Box>
  );
}
