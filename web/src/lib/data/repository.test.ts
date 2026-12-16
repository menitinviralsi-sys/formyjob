import { describe, expect, it } from "vitest";

import { previewRepository } from "../preview/repository";
import {
  createPreviewRepository,
  getFormyJobRepository,
  previewDataRepository,
} from "./repository";

describe("repository seam", () => {
  it("wraps previewRepository with async methods preserving preview data", async () => {
    const workspaceId = "11111111-1111-1111-1111-111111111111";
    const repository = createPreviewRepository();

    await expect(repository.listWorkspaces()).resolves.toEqual(
      previewRepository.listWorkspaces(),
    );
    await expect(repository.getWorkspace(workspaceId)).resolves.toEqual(
      previewRepository.getWorkspace(workspaceId),
    );
    await expect(repository.listMatters(workspaceId)).resolves.toEqual(
      previewRepository.listMatters(workspaceId),
    );
    await expect(
      repository.getMatter(workspaceId, "matter-creative-launch"),
    ).resolves.toEqual(
      previewRepository.getMatter(workspaceId, "matter-creative-launch"),
    );
    await expect(repository.listTasks(workspaceId)).resolves.toEqual(
      previewRepository.listTasks(workspaceId),
    );
    await expect(
      repository.getTask(workspaceId, "task-final-artwork"),
    ).resolves.toEqual(
      previewRepository.getTask(workspaceId, "task-final-artwork"),
    );
    await expect(repository.listFollowUps(workspaceId)).resolves.toEqual(
      previewRepository.listFollowUps(workspaceId),
    );
    await expect(
      repository.getFollowUp(workspaceId, "followup-client-feedback"),
    ).resolves.toEqual(
      previewRepository.getFollowUp(workspaceId, "followup-client-feedback"),
    );
    await expect(repository.listMembers(workspaceId)).resolves.toEqual(
      previewRepository.listMembers(workspaceId),
    );
    await expect(repository.getProfile(workspaceId)).resolves.toEqual(
      previewRepository.getProfile(workspaceId),
    );
    await expect(repository.getSettings()).resolves.toEqual(
      previewRepository.getSettings(),
    );
  });

  it("returns undefined for unknown preview entities", async () => {
    const repository = createPreviewRepository();
    await expect(
      repository.getWorkspace("unknown-workspace"),
    ).resolves.toBeUndefined();
    await expect(
      repository.getMatter("unknown-workspace", "unknown-matter"),
    ).resolves.toBeUndefined();
    await expect(
      repository.getTask("unknown-workspace", "unknown-task"),
    ).resolves.toBeUndefined();
    await expect(
      repository.getFollowUp("unknown-workspace", "unknown-follow-up"),
    ).resolves.toBeUndefined();
  });

  it("keeps PREVIEW as the active page repository before Gate 0", async () => {
    const repository = getFormyJobRepository();
    expect(repository).toBe(previewDataRepository);
    await expect(repository.getSettings()).resolves.toEqual({
      language: "Bahasa Indonesia",
      timezone: "Asia/Jakarta",
      emailNotifications: true,
      taskReminders: true,
    });
  });
});
