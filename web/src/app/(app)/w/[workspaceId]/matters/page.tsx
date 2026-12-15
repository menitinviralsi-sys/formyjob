import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import type { Metadata } from "next";

import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { PreviewTable } from "@/components/preview/PreviewTable";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Pekerjaan" };

type MattersPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function MattersPage({ params }: MattersPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const matters = previewRepository.listMatters(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Pekerjaan"
      description="Daftar pekerjaan demonstrasi untuk melihat alur kerja FormyJob."
    >
      <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: "wrap" }}>
        <LinkButton href={`/w/${workspaceId}/matters/new`} variant="contained">
          Buat pekerjaan preview
        </LinkButton>
        <Chip label={`${matters.length} data preview`} variant="outlined" />
      </Stack>
      <PreviewTable
        rows={matters}
        columns={[
          { key: "title", label: "Pekerjaan" },
          { key: "client", label: "Klien", hideOnMobile: true },
          { key: "status", label: "Status" },
          { key: "priority", label: "Prioritas", hideOnMobile: true },
          { key: "dueDate", label: "Tenggat", hideOnMobile: true },
        ]}
        baseHref={`/w/${workspaceId}/matters`}
        searchPlaceholder="Cari pekerjaan preview"
        emptyTitle="Belum ada pekerjaan preview"
      />
    </PreviewPageFrame>
  );
}
