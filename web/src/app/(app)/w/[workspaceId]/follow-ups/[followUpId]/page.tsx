import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { DetailGrid } from "@/components/preview/DetailGrid";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Detail Tindak Lanjut" };

type FollowUpDetailPageProps = {
  params: Promise<{ workspaceId: string; followUpId: string }>;
};

export default async function FollowUpDetailPage({
  params,
}: FollowUpDetailPageProps) {
  const { workspaceId, followUpId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const followUp = previewRepository.getFollowUp(workspaceId, followUpId);
  if (!followUp) {
    notFound();
  }

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title={followUp.title}
      description={followUp.notes}
    >
      <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: "wrap" }}>
        <Chip label={followUp.status} color="primary" />
        <Chip label={followUp.channel} variant="outlined" />
      </Stack>
      <DetailGrid
        items={[
          { label: "Saluran", value: followUp.channel },
          { label: "Status", value: followUp.status },
          { label: "Tenggat", value: followUp.dueAt },
          { label: "Catatan", value: followUp.notes },
        ]}
      />
      <LinkButton
        href={`/w/${workspaceId}/matters/${followUp.matterId}`}
        variant="outlined"
        sx={{ mt: 2 }}
      >
        Buka pekerjaan terkait
      </LinkButton>
    </PreviewPageFrame>
  );
}
