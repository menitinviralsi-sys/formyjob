import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { DetailGrid } from "@/components/preview/DetailGrid";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Detail Pekerjaan" };

type MatterDetailPageProps = {
  params: Promise<{ workspaceId: string; matterId: string }>;
};

export default async function MatterDetailPage({
  params,
}: MatterDetailPageProps) {
  const { workspaceId, matterId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const matter = previewRepository.getMatter(workspaceId, matterId);
  if (!matter) {
    notFound();
  }

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title={matter.title}
      description={matter.summary}
    >
      <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: "wrap" }}>
        <Chip label={matter.status} color="primary" />
        <Chip label={`Prioritas ${matter.priority}`} variant="outlined" />
      </Stack>
      <DetailGrid
        items={[
          { label: "Klien", value: matter.client },
          { label: "Status", value: matter.status },
          { label: "Prioritas", value: matter.priority },
          { label: "Tenggat", value: matter.dueDate },
          { label: "Ringkasan", value: matter.summary },
        ]}
      />
      <Stack direction="row" spacing={1} sx={{ mt: 2, flexWrap: "wrap" }}>
        <LinkButton
          href={`/w/${workspaceId}/tasks`}
          variant="outlined"
        >
          Lihat tugas terkait
        </LinkButton>
        <LinkButton
          href={`/w/${workspaceId}/follow-ups`}
          variant="outlined"
        >
          Lihat tindak lanjut
        </LinkButton>
      </Stack>
    </PreviewPageFrame>
  );
}
