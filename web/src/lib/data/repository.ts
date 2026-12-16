import { previewRepository } from "../preview/repository";
import type {
  PreviewFollowUp,
  PreviewMatter,
  PreviewMember,
  PreviewProfile,
  PreviewSettings,
  PreviewTask,
  PreviewWorkspace,
} from "../preview/types";

/**
 * Data access seam for the web application.
 *
 * Phase 3.4 keeps the preview implementation as the active page source. Once
 * Gate 0 is closed and BFF authentication exists, an implementation backed by
 * the typed API endpoints can replace `previewDataRepository` without changing
 * UI components to know about HTTP details.
 */
export interface FormyJobRepository {
  listWorkspaces(): Promise<PreviewWorkspace[]>;
  getWorkspace(workspaceId: string): Promise<PreviewWorkspace | undefined>;
  listMatters(workspaceId: string): Promise<PreviewMatter[]>;
  getMatter(
    workspaceId: string,
    matterId: string,
  ): Promise<PreviewMatter | undefined>;
  listTasks(workspaceId: string): Promise<PreviewTask[]>;
  getTask(
    workspaceId: string,
    taskId: string,
  ): Promise<PreviewTask | undefined>;
  listFollowUps(workspaceId: string): Promise<PreviewFollowUp[]>;
  getFollowUp(
    workspaceId: string,
    followUpId: string,
  ): Promise<PreviewFollowUp | undefined>;
  listMembers(workspaceId: string): Promise<PreviewMember[]>;
  getProfile(workspaceId: string): Promise<PreviewProfile | undefined>;
  getSettings(): Promise<PreviewSettings>;
}

export type PreviewRepositorySource = typeof previewRepository;

export function createPreviewRepository(
  source: PreviewRepositorySource = previewRepository,
): FormyJobRepository {
  return {
    async listWorkspaces() {
      return source.listWorkspaces();
    },
    async getWorkspace(workspaceId) {
      return source.getWorkspace(workspaceId);
    },
    async listMatters(workspaceId) {
      return source.listMatters(workspaceId);
    },
    async getMatter(workspaceId, matterId) {
      return source.getMatter(workspaceId, matterId);
    },
    async listTasks(workspaceId) {
      return source.listTasks(workspaceId);
    },
    async getTask(workspaceId, taskId) {
      return source.getTask(workspaceId, taskId);
    },
    async listFollowUps(workspaceId) {
      return source.listFollowUps(workspaceId);
    },
    async getFollowUp(workspaceId, followUpId) {
      return source.getFollowUp(workspaceId, followUpId);
    },
    async listMembers(workspaceId) {
      return source.listMembers(workspaceId);
    },
    async getProfile(workspaceId) {
      return source.getProfile(workspaceId);
    },
    async getSettings() {
      return source.getSettings();
    },
  };
}

export const previewDataRepository: FormyJobRepository =
  createPreviewRepository();

export function getFormyJobRepository(): FormyJobRepository {
  // Phase 3.4: PREVIEW remains the page data source until Gate 0 and the BFF
  // session routes are ready.
  return previewDataRepository;
}
