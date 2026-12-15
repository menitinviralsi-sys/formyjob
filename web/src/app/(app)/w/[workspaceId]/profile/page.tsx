import type { Metadata } from "next";

import { PreviewCreateForm } from "@/components/preview/PreviewCreateForm";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Profil" };

type ProfilePageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function ProfilePage({ params }: ProfilePageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const profile = previewRepository.getProfile(workspaceId);

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Profil"
      description="Pengaturan profil demonstrasi. Perubahan tidak disimpan."
    >
      <PreviewCreateForm
        title="Informasi profil"
        description="Nilai awal berasal dari data preview terpisah."
        submitLabel="Pratinjau perubahan profil"
        fields={[
          {
            name: "displayName",
            label: "Nama tampilan",
            required: true,
            defaultValue: profile?.displayName,
          },
          {
            name: "email",
            label: "Email",
            required: true,
            defaultValue: profile?.email,
          },
          {
            name: "timezone",
            label: "Zona waktu",
            required: true,
            defaultValue: profile?.timezone,
          },
        ]}
      />
    </PreviewPageFrame>
  );
}
