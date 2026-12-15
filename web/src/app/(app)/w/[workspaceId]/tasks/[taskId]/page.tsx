import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { DetailGrid } from "@/components/preview/DetailGrid";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Detail Tugas" };

type TaskDetailPageProps = {
  params: Promise<{ workspaceId: string; taskId: string }>;
};

export default async function TaskDetailPage({ params }: TaskDetailPageProps) {
  const { workspaceId, taskId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const task = previewRepository.getTask(workspaceId, taskId);
  if (!task) {
    notFound();
  }

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title={task.title}
      description={task.description}
    >
      <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: "wrap" }}>
        <Chip label={task.status} color="primary" />
        <Chip label={`Prioritas ${task.priority}`} variant="outlined" />
      </Stack>
      <DetailGrid
        items={[
          { label: "Pemilik", value: task.assignee },
          { label: "Status", value: task.status },
          { label: "Prioritas", value: task.priority },
          { label: "Tenggat", value: task.dueDate },
          { label: "Deskripsi", value: task.description },
        ]}
      />
      <LinkButton
        href={`/w/${workspaceId}/matters/${task.matterId}`}
        variant="outlined"
        sx={{ mt: 2 }}
      >
        Buka pekerjaan terkait
      </LinkButton>
    </PreviewPageFrame>
  );
}
