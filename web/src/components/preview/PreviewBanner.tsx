import Alert from "@mui/material/Alert";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";

export function PreviewBanner() {
  return (
    <Alert
      severity="info"
      variant="outlined"
      sx={{ alignItems: "center", borderRadius: 2 }}
    >
      <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
        <Chip label="PREVIEW" color="primary" size="small" />
        <span>
          Data demonstrasi ini tidak tersimpan ke backend dan bukan status
          produksi.
        </span>
      </Stack>
    </Alert>
  );
}
