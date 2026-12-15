import type { Metadata } from "next";

import { PreviewCreateForm } from "@/components/preview/PreviewCreateForm";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { LinkButton } from "@/components/ui/LinkButton";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Buat Pekerjaan Preview" };

type NewMatterPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function NewMatterPage({ params }: NewMatterPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Buat pekerjaan preview"
      description="Formulir demonstrasi. Pengiriman hanya menampilkan konfirmasi pratinjau."
    >
      <PreviewCreateForm
        title="Detail pekerjaan"
        description="Tidak ada data yang dikirim atau disimpan."
        submitLabel="Pratinjau pekerjaan"
        fields={[
          { name: "title", label: "Nama pekerjaan", required: true },
          { name: "client", label: "Klien", required: true },
          {
            name: "priority",
            label: "Prioritas",
            required: true,
            options: ["TINGGI", "SEDANG", "RENDAH"],
          },
          { name: "dueDate", label: "Tenggat", required: true },
          {
            name: "summary",
            label: "Ringkasan",
            required: true,
            multiline: true,
          },
        ]}
      />
      <LinkButton
        href={`/w/${workspaceId}/matters`}
        variant="text"
        sx={{ mt: 2 }}
      >
        Kembali ke daftar pekerjaan
      </LinkButton>
    </PreviewPageFrame>
  );
}
