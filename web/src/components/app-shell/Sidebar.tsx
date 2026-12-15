"use client";

import NextLink from "next/link";
import { usePathname } from "next/navigation";
import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import List from "@mui/material/List";
import ListItemButton from "@mui/material/ListItemButton";
import ListItemIcon from "@mui/material/ListItemIcon";
import ListItemText from "@mui/material/ListItemText";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";

import { FormyJobLogo } from "@/components/brand/FormyJobLogo";
import { primaryNavigation } from "@/config/navigation";
import { previewRepository } from "@/lib/preview/repository";

type SidebarProps = {
  workspaceId: string;
  onNavigate?: () => void;
};

export function Sidebar({ workspaceId, onNavigate }: SidebarProps) {
  const pathname = usePathname();
  const workspace = previewRepository.getWorkspace(workspaceId);

  return (
    <Box
      sx={{
        height: "100%",
        display: "flex",
        flexDirection: "column",
        backgroundColor: "#082B65",
        color: "#E2E8F0",
      }}
    >
      <Box sx={{ px: 3, pt: 3, pb: 2.5 }}>
        <Box
          component={NextLink}
          href={`/w/${workspaceId}/dashboard`}
          onClick={onNavigate}
          aria-label="FormyJob dashboard"
          sx={{ display: "inline-flex" }}
        >
          <FormyJobLogo variant="dark" width={176} />
        </Box>
        <Typography
          variant="caption"
          sx={{ display: "block", mt: 1.5, color: "rgba(255,255,255,0.62)" }}
        >
          Atur pekerjaan. Jaga tindak lanjut.
        </Typography>
      </Box>

      <Divider sx={{ borderColor: "rgba(255,255,255,0.12)" }} />

      <Box
        sx={{
          mx: 1.5,
          my: 2,
          p: 1.75,
          borderRadius: 2,
          border: "1px solid rgba(255,255,255,0.14)",
          backgroundColor: "rgba(255,255,255,0.05)",
        }}
      >
        <Typography
          variant="overline"
          sx={{ color: "rgba(255,255,255,0.58)", lineHeight: 1.4 }}
        >
          Workspace preview
        </Typography>
        <Typography
          variant="body2"
          sx={{
            mt: 0.5,
            fontWeight: 600,
          }}
        >
          {workspace?.name ?? "Workspace preview"}
        </Typography>
        <Chip
          label="Mode preview"
          size="small"
          sx={{
            mt: 1.25,
            color: "rgba(255,255,255,0.82)",
            borderColor: "rgba(255,255,255,0.22)",
            backgroundColor: "rgba(255,255,255,0.06)",
          }}
          variant="outlined"
        />
        <Button
          component={NextLink}
          href="/workspaces"
          onClick={onNavigate}
          color="inherit"
          size="small"
          sx={{ mt: 1.5, px: 0, justifyContent: "flex-start" }}
        >
          Ganti workspace
        </Button>
      </Box>

      <List
        aria-label="Navigasi utama"
        sx={{ px: 1.5, flex: 1, overflowY: "auto" }}
      >
        {primaryNavigation.map((item) => {
          const href = item.href?.(workspaceId);
          const selected = href
            ? pathname === href || pathname.startsWith(`${href}/`)
            : false;
          const Icon = item.icon;

          const content = (
            <>
              <ListItemIcon sx={{ minWidth: 40, color: "inherit" }}>
                <Icon fontSize="small" aria-hidden="true" />
              </ListItemIcon>
              <ListItemText
                primary={item.label}
                slotProps={{
                  primary: { sx: { fontSize: 14, fontWeight: 600 } },
                }}
              />
              {item.disabled ? (
                <Chip
                  label="Segera"
                  size="small"
                  sx={{
                    height: 22,
                    color: "rgba(255,255,255,0.62)",
                    borderColor: "rgba(255,255,255,0.18)",
                    backgroundColor: "transparent",
                  }}
                  variant="outlined"
                />
              ) : null}
            </>
          );

          if (item.disabled || !href) {
            return (
              <ListItemButton
                key={item.label}
                disabled
                aria-label={`${item.label} — ${item.hint ?? "belum aktif"}`}
                sx={{
                  color: "rgba(255,255,255,0.38)",
                  "&.Mui-disabled": { opacity: 1 },
                }}
              >
                {content}
              </ListItemButton>
            );
          }

          return (
            <ListItemButton
              key={item.label}
              component={NextLink}
              href={href}
              selected={selected}
              onClick={onNavigate}
              aria-current={selected ? "page" : undefined}
              sx={{
                color: "rgba(255,255,255,0.76)",
                "&:hover": { backgroundColor: "rgba(255,255,255,0.07)" },
                "&.Mui-selected": {
                  color: "#FFFFFF",
                  backgroundColor: "rgba(37, 99, 235, 0.38)",
                },
                "&.Mui-selected:hover": {
                  backgroundColor: "rgba(37, 99, 235, 0.46)",
                },
              }}
            >
              {content}
            </ListItemButton>
          );
        })}
      </List>

      <Box
        sx={{
          px: 2.5,
          py: 2,
          borderTop: "1px solid rgba(255,255,255,0.12)",
        }}
      >
        <Chip
          label="Phase 3.2"
          size="small"
          sx={{
            color: "#FFFFFF",
            backgroundColor: "rgba(37, 99, 235, 0.55)",
          }}
        />
        <Typography
          variant="caption"
          sx={{ display: "block", mt: 1, color: "rgba(255,255,255,0.56)" }}
        >
          Demo preview · API belum aktif
        </Typography>
      </Box>
    </Box>
  );
}
