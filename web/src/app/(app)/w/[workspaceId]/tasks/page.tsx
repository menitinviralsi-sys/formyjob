import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import type { Metadata } from "next";

import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { PreviewTable } from "@/components/preview/PreviewTable";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Tugas" };

type TasksPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function TasksPage({ params }: TasksPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const tasks = previewRepository.listTasks(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Tugas"
      description="Daftar tugas demonstrasi dengan pemilik, prioritas, dan tenggat."
    >
      <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: "wrap" }}>
        <LinkButton href={`/w/${workspaceId}/tasks/new`} variant="contained">
          Buat tugas preview
        </LinkButton>
        <Chip label={`${tasks.length} data preview`} variant="outlined" />
      </Stack>
      <PreviewTable
        rows={tasks}
        columns={[
          { key: "title", label: "Tugas" },
          { key: "assignee", label: "Pemilik", hideOnMobile: true },
          { key: "status", label: "Status" },
          { key: "priority", label: "Prioritas", hideOnMobile: true },
          { key: "dueDate", label: "Tenggat", hideOnMobile: true },
        ]}
        baseHref={`/w/${workspaceId}/tasks`}
        searchPlaceholder="Cari tugas preview"
        emptyTitle="Belum ada tugas preview"
      />
    </PreviewPageFrame>
  );
}
