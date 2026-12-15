import Chip from "@mui/material/Chip";
import type { Metadata } from "next";

import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { PreviewTable } from "@/components/preview/PreviewTable";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Tindak Lanjut" };

type FollowUpsPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function FollowUpsPage({ params }: FollowUpsPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const followUps = previewRepository.listFollowUps(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Tindak lanjut"
      description="Daftar tindak lanjut demonstrasi untuk pekerjaan dan koordinasi."
    >
      <Chip
        label={`${followUps.length} data preview`}
        variant="outlined"
        sx={{ mb: 2 }}
      />
      <PreviewTable
        rows={followUps}
        columns={[
          { key: "title", label: "Tindak lanjut" },
          {
            key: "channel",
            label: "Saluran",
            hideOnMobile: true,
          },
          { key: "status", label: "Status" },
          { key: "dueAt", label: "Tenggat", hideOnMobile: true },
        ]}
        baseHref={`/w/${workspaceId}/follow-ups`}
        searchPlaceholder="Cari tindak lanjut preview"
        emptyTitle="Belum ada tindak lanjut preview"
      />
    </PreviewPageFrame>
  );
}
