import {
  previewFollowUps,
  previewMatters,
  previewMembers,
  previewProfiles,
  previewSettings,
  previewTasks,
  previewWorkspaces,
} from "./data";

export const previewRepository = {
  listWorkspaces: () => previewWorkspaces,
  getWorkspace: (workspaceId: string) =>
    previewWorkspaces.find((workspace) => workspace.id === workspaceId),
  listMatters: (workspaceId: string) =>
    previewMatters.filter((matter) => matter.workspaceId === workspaceId),
  getMatter: (workspaceId: string, matterId: string) =>
    previewMatters.find(
      (matter) =>
        matter.workspaceId === workspaceId && matter.id === matterId,
    ),
  listTasks: (workspaceId: string) =>
    previewTasks.filter((task) => task.workspaceId === workspaceId),
  getTask: (workspaceId: string, taskId: string) =>
    previewTasks.find(
      (task) => task.workspaceId === workspaceId && task.id === taskId,
    ),
  listFollowUps: (workspaceId: string) =>
    previewFollowUps.filter(
      (followUp) => followUp.workspaceId === workspaceId,
    ),
  getFollowUp: (workspaceId: string, followUpId: string) =>
    previewFollowUps.find(
      (followUp) =>
        followUp.workspaceId === workspaceId && followUp.id === followUpId,
    ),
  listMembers: (workspaceId: string) =>
    previewMembers.filter((member) => member.workspaceId === workspaceId),
  getProfile: (workspaceId: string) => previewProfiles[workspaceId],
  getSettings: () => previewSettings,
};
