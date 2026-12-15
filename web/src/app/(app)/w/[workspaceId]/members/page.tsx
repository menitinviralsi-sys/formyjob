import Chip from "@mui/material/Chip";
import type { Metadata } from "next";

import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { PreviewTable } from "@/components/preview/PreviewTable";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Anggota Workspace" };

type MembersPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function MembersPage({ params }: MembersPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const members = previewRepository.listMembers(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Anggota workspace"
      description="Daftar anggota demonstrasi, peran, dan status akses."
    >
      <Chip
        label={`${members.length} anggota preview`}
        variant="outlined"
        sx={{ mb: 2 }}
      />
      <PreviewTable
        rows={members}
        columns={[
          { key: "name", label: "Nama" },
          { key: "email", label: "Email", hideOnMobile: true },
          { key: "role", label: "Peran" },
          { key: "organizationPosition", label: "Posisi", hideOnMobile: true },
          { key: "status", label: "Status", hideOnMobile: true },
        ]}
        searchPlaceholder="Cari anggota preview"
        emptyTitle="Belum ada anggota preview"
      />
    </PreviewPageFrame>
  );
}
