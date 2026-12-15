import type {
  PreviewFollowUp,
  PreviewMatter,
  PreviewMember,
  PreviewProfile,
  PreviewSettings,
  PreviewTask,
  PreviewWorkspace,
} from "./types";

export const previewWorkspaces: PreviewWorkspace[] = [
  {
    id: "11111111-1111-1111-1111-111111111111",
    name: "Studio Nusantara",
    description: "Workspace preview untuk pekerjaan layanan dan klien.",
    status: "AKTIF",
    role: "OWNER",
    updatedAt: "16 Des 2026",
  },
  {
    id: "22222222-2222-2222-2222-222222222222",
    name: "Tim Operasi",
    description: "Workspace preview untuk koordinasi operasional tim.",
    status: "AKTIF",
    role: "ADMIN",
    updatedAt: "15 Des 2026",
  },
];

export const previewMatters: PreviewMatter[] = [
  {
    id: "matter-creative-launch",
    workspaceId: previewWorkspaces[0].id,
    title: "Peluncuran kampanye kreatif",
    client: "PT Cahaya Utama",
    status: "DALAM_PROGRESS",
    priority: "TINGGI",
    dueDate: "18 Des 2026",
    summary:
      "Menyelaraskan konsep kampanye, jadwal produksi, dan persetujuan klien.",
  },
  {
    id: "matter-brand-refresh",
    workspaceId: previewWorkspaces[0].id,
    title: "Pembaruan identitas brand",
    client: "Mitra Karya",
    status: "MENUNGGU",
    priority: "SEDANG",
    dueDate: "22 Des 2026",
    summary:
      "Menyiapkan revisi visual dan memperoleh persetujuan pemilik brand.",
  },
  {
    id: "matter-operation-review",
    workspaceId: previewWorkspaces[1].id,
    title: "Review operasi triwulan",
    client: "Internal",
    status: "AKTIF",
    priority: "SEDANG",
    dueDate: "20 Des 2026",
    summary:
      "Merangkum temuan operasi dan daftar tindak lanjut untuk rapat tim.",
  },
];

export const previewTasks: PreviewTask[] = [
  {
    id: "task-final-artwork",
    workspaceId: previewWorkspaces[0].id,
    matterId: "matter-creative-launch",
    title: "Finalisasi artwork kampanye",
    status: "DALAM_PROGRESS",
    priority: "TINGGI",
    dueDate: "17 Des 2026",
    assignee: "Nadia",
    description:
      "Menutup revisi desain terakhir dan menyiapkan aset untuk produksi.",
  },
  {
    id: "task-client-review",
    workspaceId: previewWorkspaces[0].id,
    matterId: "matter-creative-launch",
    title: "Sesi review bersama klien",
    status: "MENUNGGU",
    priority: "TINGGI",
    dueDate: "18 Des 2026",
    assignee: "Ari",
    description:
      "Memastikan keputusan klien tercatat dan ditindaklanjuti.",
  },
  {
    id: "task-brand-guide",
    workspaceId: previewWorkspaces[0].id,
    matterId: "matter-brand-refresh",
    title: "Susun panduan brand ringkas",
    status: "AKTIF",
    priority: "SEDANG",
    dueDate: "21 Des 2026",
    assignee: "Raka",
    description:
      "Menyusun aturan penggunaan logo, warna, dan tipe huruf.",
  },
  {
    id: "task-quarterly-summary",
    workspaceId: previewWorkspaces[1].id,
    matterId: "matter-operation-review",
    title: "Ringkas temuan triwulan",
    status: "AKTIF",
    priority: "SEDANG",
    dueDate: "19 Des 2026",
    assignee: "Dimas",
    description:
      "Menggabungkan data operasional menjadi ringkasan yang dapat ditindaklanjuti.",
  },
];

export const previewFollowUps: PreviewFollowUp[] = [
  {
    id: "followup-client-feedback",
    workspaceId: previewWorkspaces[0].id,
    matterId: "matter-creative-launch",
    title: "Minta konfirmasi feedback klien",
    status: "MENUNGGU",
    channel: "EMAIL",
    dueAt: "17 Des 2026, 10:00",
    notes: "Minta keputusan atas dua opsi visual yang tersisa.",
  },
  {
    id: "followup-production-sync",
    workspaceId: previewWorkspaces[0].id,
    matterId: "matter-creative-launch",
    title: "Sinkronisasi produksi",
    status: "MENUNGGU",
    channel: "RAPAT",
    dueAt: "18 Des 2026, 14:00",
    notes: "Konfirmasi kapasitas produksi dan jadwal pengiriman.",
  },
  {
    id: "followup-operation-review",
    workspaceId: previewWorkspaces[1].id,
    matterId: "matter-operation-review",
    title: "Konfirmasi pemilik tindak lanjut",
    status: "SELESAI",
    channel: "TELEPON",
    dueAt: "15 Des 2026, 16:30",
    notes: "Setiap temuan telah memiliki pemilik dan tenggat.",
  },
];

export const previewMembers: PreviewMember[] = [
  {
    id: "member-nadia",
    workspaceId: previewWorkspaces[0].id,
    name: "Nadia Pratama",
    email: "nadia.preview@example.test",
    role: "OWNER",
    status: "AKTIF",
    organizationPosition: "OWNER",
  },
  {
    id: "member-ari",
    workspaceId: previewWorkspaces[0].id,
    name: "Ari Kurnia",
    email: "ari.preview@example.test",
    role: "ADMIN",
    status: "AKTIF",
    organizationPosition: "MANAGER",
  },
  {
    id: "member-raka",
    workspaceId: previewWorkspaces[0].id,
    name: "Raka Saputra",
    email: "raka.preview@example.test",
    role: "MEMBER",
    status: "AKTIF",
    organizationPosition: "STAFF",
  },
  {
    id: "member-dimas",
    workspaceId: previewWorkspaces[1].id,
    name: "Dimas Putra",
    email: "dimas.preview@example.test",
    role: "ADMIN",
    status: "AKTIF",
    organizationPosition: "MANAGER",
  },
];

export const previewProfiles: Record<string, PreviewProfile> = {
  [previewWorkspaces[0].id]: {
    displayName: "Nadia Pratama",
    email: "nadia.preview@example.test",
    role: "OWNER",
    timezone: "Asia/Jakarta",
  },
  [previewWorkspaces[1].id]: {
    displayName: "Dimas Putra",
    email: "dimas.preview@example.test",
    role: "ADMIN",
    timezone: "Asia/Jakarta",
  },
};

export const previewSettings: PreviewSettings = {
  language: "Bahasa Indonesia",
  timezone: "Asia/Jakarta",
  emailNotifications: true,
  taskReminders: true,
};
