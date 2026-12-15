import ErrorOutlineRoundedIcon from "@mui/icons-material/ErrorOutlineRounded";
import InboxOutlinedIcon from "@mui/icons-material/InboxOutlined";
import Box from "@mui/material/Box";
import CircularProgress from "@mui/material/CircularProgress";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

import { brandColors } from "@/theme/theme";

type StateVariant = "loading" | "empty" | "error";

type StatePanelProps = {
  variant: StateVariant;
  title: string;
  description: string;
  action?: ReactNode;
  minHeight?: number | string;
};

const variantLabels: Record<StateVariant, string> = {
  loading: "Memuat",
  empty: "Belum ada data",
  error: "Terjadi kesalahan",
};

export function StatePanel({
  variant,
  title,
  description,
  action,
  minHeight = 260,
}: StatePanelProps) {
  const isLoading = variant === "loading";
  const isError = variant === "error";

  return (
    <Box
      role={isError ? "alert" : "status"}
      aria-live="polite"
      aria-busy={isLoading}
      sx={{
        minHeight,
        display: "grid",
        placeItems: "center",
        p: { xs: 3, sm: 4 },
        border: `1px solid ${brandColors.divider}`,
        borderRadius: 3,
        backgroundColor: brandColors.surface,
        textAlign: "center",
      }}
    >
      <Stack spacing={2} sx={{ maxWidth: 480, alignItems: "center" }}>
        <Box
          sx={{
            width: 56,
            height: 56,
            borderRadius: 2,
            display: "grid",
            placeItems: "center",
            color: isError ? "error.main" : "primary.main",
            backgroundColor: isError
              ? "rgba(220, 38, 38, 0.08)"
              : "rgba(37, 99, 235, 0.08)",
          }}
        >
          {isLoading ? (
            <CircularProgress size={28} color="inherit" />
          ) : isError ? (
            <ErrorOutlineRoundedIcon aria-hidden="true" />
          ) : (
            <InboxOutlinedIcon aria-hidden="true" />
          )}
        </Box>
        <Box>
          <Typography variant="overline" color="text.secondary">
            {variantLabels[variant]}
          </Typography>
          <Typography variant="h6" component="h2" sx={{ mt: 0.5 }}>
            {title}
          </Typography>
          <Typography color="text.secondary" sx={{ mt: 1 }}>
            {description}
          </Typography>
        </Box>
        {action}
      </Stack>
    </Box>
  );
}
