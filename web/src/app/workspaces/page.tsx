import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { AppShell } from "@/components/app-shell/AppShell";
import { PreviewBanner } from "@/components/preview/PreviewBanner";
import { LinkButton } from "@/components/ui/LinkButton";
import { PageHeader } from "@/components/ui/PageHeader";
import { previewRepository } from "@/lib/preview/repository";

export const metadata: Metadata = {
  title: "Workspace",
  description: "Pemilihan workspace preview FormyJob.",
  alternates: {
    canonical: "/workspaces",
  },
};

export default function WorkspacesPage() {
  const workspaces = previewRepository.listWorkspaces();

  return (
    <AppShell workspaceId={workspaces[0].id}>
      <Stack spacing={3}>
        <PageHeader
          eyebrow="Workspace"
          title="Pilih workspace"
          description="Daftar workspace demonstrasi untuk melihat navigasi aplikasi FormyJob."
          badge={<Chip label="PREVIEW" color="primary" variant="outlined" />}
        />
        <PreviewBanner />
        <Stack spacing={2}>
          {workspaces.map((workspace) => (
            <Card key={workspace.id}>
              <CardContent sx={{ p: { xs: 3, sm: 4 } }}>
                <Stack
                  direction={{ xs: "column", sm: "row" }}
                  spacing={2}
                  sx={{
                    justifyContent: "space-between",
                    alignItems: { xs: "stretch", sm: "center" },
                  }}
                >
                  <Stack spacing={0.75}>
                    <Typography variant="h6">{workspace.name}</Typography>
                    <Typography color="text.secondary">
                      {workspace.description}
                    </Typography>
                    <Stack direction="row" spacing={1} sx={{ flexWrap: "wrap" }}>
                      <Chip label={workspace.status} size="small" />
                      <Chip label={workspace.role} size="small" variant="outlined" />
                      <Chip
                        label={`Diperbarui ${workspace.updatedAt}`}
                        size="small"
                        variant="outlined"
                      />
                    </Stack>
                  </Stack>
                  <LinkButton
                    href={`/w/${workspace.id}/dashboard`}
                    variant="contained"
                  >
                    Buka workspace
                  </LinkButton>
                </Stack>
              </CardContent>
            </Card>
          ))}
        </Stack>
      </Stack>
    </AppShell>
  );
}
