"use client";

import MenuRoundedIcon from "@mui/icons-material/MenuRounded";
import AppBar from "@mui/material/AppBar";
import Box from "@mui/material/Box";
import Breadcrumbs from "@mui/material/Breadcrumbs";
import Chip from "@mui/material/Chip";
import IconButton from "@mui/material/IconButton";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import { usePathname } from "next/navigation";

type TopBarProps = {
  onOpenMenu: () => void;
};

function getPageLabel(pathname: string): string {
  if (pathname === "/workspaces") {
    return "Workspace";
  }
  if (pathname.includes("/dashboard")) {
    return "Dashboard";
  }
  if (pathname.includes("/matters")) {
    return "Pekerjaan";
  }
  if (pathname.includes("/follow-ups")) {
    return "Tindak lanjut";
  }
  if (pathname.includes("/tasks")) {
    return "Tugas";
  }
  if (pathname.includes("/members")) {
    return "Anggota";
  }
  if (pathname.includes("/profile")) {
    return "Profil";
  }
  if (pathname.includes("/settings")) {
    return "Pengaturan";
  }

  return "Ruang kerja";
}

export function TopBar({ onOpenMenu }: TopBarProps) {
  const pathname = usePathname();
  const pageLabel = getPageLabel(pathname);

  return (
    <AppBar
      position="sticky"
      color="inherit"
      elevation={0}
      sx={{
        top: 0,
        zIndex: (theme) => theme.zIndex.appBar,
        borderBottom: 1,
        borderColor: "divider",
        backgroundColor: "rgba(255,255,255,0.92)",
        backdropFilter: "blur(10px)",
      }}
    >
      <Toolbar sx={{ gap: 1.5, minHeight: { xs: 64, md: 72 } }}>
        <IconButton
          edge="start"
          onClick={onOpenMenu}
          aria-label="Buka navigasi"
          sx={{ display: { md: "none" } }}
        >
          <MenuRoundedIcon />
        </IconButton>

        <Box sx={{ flex: 1, minWidth: 0 }}>
          <Breadcrumbs
            aria-label="Breadcrumb"
            sx={{ "& .MuiBreadcrumbs-separator": { mx: 0.75 } }}
          >
            <Typography variant="caption" color="text.secondary">
              FormyJob
            </Typography>
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              {pageLabel}
            </Typography>
          </Breadcrumbs>
        </Box>

        <Chip
          label="Mode preview"
          size="small"
          variant="outlined"
          sx={{ display: { xs: "none", sm: "inline-flex" } }}
        />
      </Toolbar>
    </AppBar>
  );
}
