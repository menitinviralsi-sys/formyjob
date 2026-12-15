import type { ReactNode } from "react";

import { AppShell } from "@/components/app-shell/AppShell";

type WorkspaceLayoutProps = {
  children: ReactNode;
  params: Promise<{ workspaceId: string }>;
};

export default async function WorkspaceLayout({
  children,
  params,
}: WorkspaceLayoutProps) {
  const { workspaceId } = await params;

  return <AppShell workspaceId={workspaceId}>{children}</AppShell>;
}
