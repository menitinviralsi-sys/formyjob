import type { Metadata } from "next";

import { PreviewCreateForm } from "@/components/preview/PreviewCreateForm";
import { PreviewPageFrame } from "@/components/preview/PreviewPageFrame";
import { previewRepository } from "@/lib/preview/repository";
import { requirePreviewWorkspace } from "@/lib/preview/require-workspace";

export const metadata: Metadata = { title: "Pengaturan" };

type SettingsPageProps = {
  params: Promise<{ workspaceId: string }>;
};

export default async function SettingsPage({ params }: SettingsPageProps) {
  const { workspaceId } = await params;
  const workspace = requirePreviewWorkspace(workspaceId);
  const settings = previewRepository.getSettings();

  return (
    <PreviewPageFrame
      eyebrow={workspace.name}
      title="Pengaturan"
      description="Preferensi dasar demonstrasi. Perubahan tidak disimpan."
    >
      <PreviewCreateForm
        title="Preferensi workspace"
        description="Nilai awal berasal dari data preview terpisah."
        submitLabel="Pratinjau pengaturan"
        fields={[
          {
            name: "language",
            label: "Bahasa",
            required: true,
            options: [settings.language],
          },
          {
            name: "timezone",
            label: "Zona waktu",
            required: true,
            options: [settings.timezone],
          },
          {
            name: "emailNotifications",
            label: "Notifikasi email",
            required: true,
            options: [settings.emailNotifications ? "AKTIF" : "NONAKTIF"],
          },
          {
            name: "taskReminders",
            label: "Pengingat tugas",
            required: true,
            options: [settings.taskReminders ? "AKTIF" : "NONAKTIF"],
          },
        ]}
      />
    </PreviewPageFrame>
  );
}
