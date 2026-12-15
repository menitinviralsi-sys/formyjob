import { notFound } from "next/navigation";

import { previewRepository } from "./repository";

export function requirePreviewWorkspace(workspaceId: string) {
  const workspace = previewRepository.getWorkspace(workspaceId);
  if (!workspace) {
    notFound();
  }
  return workspace;
}
