import ConstructionOutlinedIcon from "@mui/icons-material/ConstructionOutlined";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

type PlaceholderPanelProps = {
  title: string;
  description: string;
  note?: string;
  children?: ReactNode;
};

export function PlaceholderPanel({
  title,
  description,
  note,
  children,
}: PlaceholderPanelProps) {
  return (
    <Card>
      <CardContent sx={{ p: { xs: 3, sm: 4 } }}>
        <Stack spacing={2.5}>
          <Stack direction="row" spacing={1.5} sx={{ alignItems: "center" }}>
            <Box
              sx={{
                width: 48,
                height: 48,
                borderRadius: 2,
                display: "grid",
                placeItems: "center",
                color: "warning.main",
                backgroundColor: "rgba(217, 119, 6, 0.10)",
              }}
            >
              <ConstructionOutlinedIcon aria-hidden="true" />
            </Box>
            <Chip label="Belum aktif" color="warning" variant="outlined" />
          </Stack>

          <Box>
            <Typography variant="h5" component="h1">
              {title}
            </Typography>
            <Typography color="text.secondary" sx={{ mt: 1 }}>
              {description}
            </Typography>
          </Box>

          {note ? (
            <Alert severity="info" variant="outlined">
              {note}
            </Alert>
          ) : null}

          {children}
        </Stack>
      </CardContent>
    </Card>
  );
}
