import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

import { FormyJobLogo } from "@/components/brand/FormyJobLogo";
import { AppLink } from "@/components/ui/AppLink";

type AuthShellProps = {
  children: ReactNode;
};

export function AuthShell({ children }: AuthShellProps) {
  return (
    <Box
      sx={{
        minHeight: "100dvh",
        display: "flex",
        flexDirection: "column",
        background:
          "radial-gradient(circle at 12% 0%, rgba(37, 99, 235, 0.10), transparent 38%), #F8FAFC",
      }}
    >
      <Box component="header" sx={{ px: { xs: 2.5, sm: 4 }, py: 3 }}>
        <AppLink
          href="/"
          aria-label="Kembali ke beranda FormyJob"
          underline="none"
          sx={{ display: "inline-flex" }}
        >
          <FormyJobLogo variant="light" width={164} priority />
        </AppLink>
      </Box>

      <Box
        component="main"
        sx={{
          flex: 1,
          display: "grid",
          placeItems: "center",
          px: { xs: 2, sm: 3 },
          pb: 6,
        }}
      >
        <Box sx={{ width: "100%", maxWidth: 560 }}>{children}</Box>
      </Box>

      <Box
        component="footer"
        sx={{
          px: { xs: 2.5, sm: 4 },
          py: 2.5,
          textAlign: "center",
          borderTop: 1,
          borderColor: "divider",
        }}
      >
        <Typography variant="caption" color="text.secondary">
          <AppLink href="/" sx={{ color: "primary.main", fontWeight: 600 }}>
            Kembali ke beranda
          </AppLink>
          {" · "}
          FormyJob Phase 1
        </Typography>
      </Box>
    </Box>
  );
}
