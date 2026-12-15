import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Metadata } from "next";

import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = {
  title: "Dashboard",
  description: "Dashboard workspace FormyJob.",
};

type DashboardPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function DashboardPage({ params }: DashboardPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const matters = previewRepository.listMatters(workspaceId);
  const tasks = previewRepository.listTasks(workspaceId);
  const followUps = previewRepository.listFollowUps(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Dashboard"
      description="Ringkasan demonstrasi untuk pekerjaan, tugas, dan tindak lanjut workspace."
    >
      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: {
            xs: "1fr",
            sm: "repeat(2, 1fr)",
            lg: "repeat(4, 1fr)",
          },
          gap: 2.5,
        }}
      >
        {[
          ["Pekerjaan", matters.length],
          ["Tugas", tasks.length],
          ["Tindak lanjut", followUps.length],
          ["Anggota", previewRepository.listMembers(workspaceId).length],
        ].map(([label, value]) => (
          <Card key={String(label)}>
            <CardContent sx={{ p: 3 }}>
              <Typography variant="overline" color="text.secondary">
                {label}
              </Typography>
              <Typography variant="h3" sx={{ mt: 1 }}>
                {value}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Data demonstrasi
              </Typography>
            </CardContent>
          </Card>
        ))}
      </Box>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", lg: "1fr 1fr" },
          gap: 2.5,
          mt: 3,
        }}
      >
        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="h6">Pekerjaan terbaru</Typography>
            <Stack spacing={1.5} sx={{ mt: 2 }}>
              {matters.slice(0, 3).map((matter) => (
                <Stack
                  key={matter.id}
                  direction="row"
                  spacing={1}
                  sx={{ justifyContent: "space-between", alignItems: "center" }}
                >
                  <Box>
                    <Typography sx={{ fontWeight: 600 }}>{matter.title}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {matter.client}
                    </Typography>
                  </Box>
                  <Chip label={matter.status} size="small" variant="outlined" />
                </Stack>
              ))}
            </Stack>
            <LinkButton
              href={`/w/${workspaceId}/matters`}
              variant="outlined"
              sx={{ mt: 2.5 }}
            >
              Buka daftar pekerjaan
            </LinkButton>
          </CardContent>
        </Card>

        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="h6">Tugas dan tindak lanjut</Typography>
            <Stack spacing={1.5} sx={{ mt: 2 }}>
              {tasks.slice(0, 2).map((task) => (
                <Stack key={task.id} spacing={0.25}>
                  <Typography sx={{ fontWeight: 600 }}>{task.title}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    Tenggat {task.dueDate}
                  </Typography>
                </Stack>
              ))}
              {followUps.slice(0, 2).map((followUp) => (
                <Stack key={followUp.id} spacing={0.25}>
                  <Typography sx={{ fontWeight: 600 }}>{followUp.title}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    {followUp.channel} · {followUp.dueAt}
                  </Typography>
                </Stack>
              ))}
            </Stack>
            <Stack direction="row" spacing={1} sx={{ mt: 2.5, flexWrap: "wrap" }}>
              <LinkButton
                href={`/w/${workspaceId}/tasks`}
                variant="outlined"
              >
                Lihat tugas
              </LinkButton>
              <LinkButton
                href={`/w/${workspaceId}/follow-ups`}
                variant="outlined"
              >
                Lihat tindak lanjut
              </LinkButton>
            </Stack>
          </CardContent>
        </Card>
      </Box>
    </PreviewPageFrame>
  );
}
