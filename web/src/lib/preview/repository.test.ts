import { describe, expect, it } from "vitest";

import { previewRepository } from "./repository";

describe("previewRepository", () => {
  it("returns only preview records for the requested workspace", () => {
    const workspaceId = "11111111-1111-1111-1111-111111111111";

    expect(
      previewRepository.listMatters(workspaceId).every(
        (matter) => matter.workspaceId === workspaceId,
      ),
    ).toBe(true);
    expect(
      previewRepository.listTasks(workspaceId).every(
        (task) => task.workspaceId === workspaceId,
      ),
    ).toBe(true);
  });

  it("returns undefined for unknown detail IDs", () => {
    expect(
      previewRepository.getMatter(
        "11111111-1111-1111-1111-111111111111",
        "unknown",
      ),
    ).toBeUndefined();
    expect(
      previewRepository.getTask(
        "11111111-1111-1111-1111-111111111111",
        "unknown",
      ),
    ).toBeUndefined();
  });

  it("keeps preview settings separate from runtime API configuration", () => {
    expect(previewRepository.getSettings()).toEqual({
      language: "Bahasa Indonesia",
      timezone: "Asia/Jakarta",
      emailNotifications: true,
      taskReminders: true,
    });
  });
});
