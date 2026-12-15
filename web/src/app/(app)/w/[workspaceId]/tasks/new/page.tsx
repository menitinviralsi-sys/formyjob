import type { Metadata } from "next";

import { PreviewCreateForm } from "@/components/preview/PreviewCreateForm";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { LinkButton } from "@/components/ui/LinkButton";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Buat Tugas Preview" };

type NewTaskPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function NewTaskPage({ params }: NewTaskPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const matters = previewRepository.listMatters(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Buat tugas preview"
      description="Formulir demonstrasi. Pengiriman hanya menampilkan konfirmasi pratinjau."
    >
      <PreviewCreateForm
        title="Detail tugas"
        description="Tidak ada data yang dikirim atau disimpan."
        submitLabel="Pratinjau tugas"
        fields={[
          { name: "title", label: "Nama tugas", required: true },
          {
            name: "matter",
            label: "Pekerjaan terkait",
            required: true,
            options: matters.map((matter) => matter.title),
          },
          { name: "assignee", label: "Pemilik", required: true },
          {
            name: "priority",
            label: "Prioritas",
            required: true,
            options: ["TINGGI", "SEDANG", "RENDAH"],
          },
          { name: "dueDate", label: "Tenggat", required: true },
          {
            name: "description",
            label: "Deskripsi",
            required: true,
            multiline: true,
          },
        ]}
      />
      <LinkButton
        href={`/w/${workspaceId}/tasks`}
        variant="text"
        sx={{ mt: 2 }}
      >
        Kembali ke daftar tugas
      </LinkButton>
    </PreviewPageFrame>
  );
}
