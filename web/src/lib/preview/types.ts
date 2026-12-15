export type PreviewStatus =
  | "AKTIF"
  | "DALAM_PROGRESS"
  | "MENUNGGU"
  | "SELESAI"
  | "DITUTUP";

export type PreviewWorkspace = {
  id: string;
  name: string;
  description: string;
  status: "AKTIF" | "DITUTUP";
  role: "OWNER" | "ADMIN" | "MEMBER";
  updatedAt: string;
};

export type PreviewMatter = {
  id: string;
  workspaceId: string;
  title: string;
  client: string;
  status: PreviewStatus;
  priority: "TINGGI" | "SEDANG" | "RENDAH";
  dueDate: string;
  summary: string;
};

export type PreviewTask = {
  id: string;
  workspaceId: string;
  matterId: string;
  title: string;
  status: PreviewStatus;
  priority: "TINGGI" | "SEDANG" | "RENDAH";
  dueDate: string;
  assignee: string;
  description: string;
};

export type PreviewFollowUp = {
  id: string;
  workspaceId: string;
  matterId: string;
  title: string;
  status: "MENUNGGU" | "SELESAI";
  channel: "EMAIL" | "RAPAT" | "TELEPON";
  dueAt: string;
  notes: string;
};

export type PreviewMember = {
  id: string;
  workspaceId: string;
  name: string;
  email: string;
  role: "OWNER" | "ADMIN" | "MEMBER";
  status: "AKTIF" | "DITUTUP";
  organizationPosition: string;
};

export type PreviewProfile = {
  displayName: string;
  email: string;
  role: string;
  timezone: string;
};

export type PreviewSettings = {
  language: "Bahasa Indonesia";
  timezone: "Asia/Jakarta";
  emailNotifications: true;
  taskReminders: true;
};
