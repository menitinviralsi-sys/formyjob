import DashboardOutlinedIcon from "@mui/icons-material/DashboardOutlined";
import EventNoteOutlinedIcon from "@mui/icons-material/EventNoteOutlined";
import SettingsOutlinedIcon from "@mui/icons-material/SettingsOutlined";
import TaskAltOutlinedIcon from "@mui/icons-material/TaskAltOutlined";
import WorkOutlineRoundedIcon from "@mui/icons-material/WorkOutlineRounded";
import WorkspacesOutlinedIcon from "@mui/icons-material/WorkspacesOutlined";

export type NavigationItem = {
  label: string;
  icon: typeof DashboardOutlinedIcon;
  href?: (workspaceId: string) => string;
  disabled?: boolean;
  hint?: string;
};

export const primaryNavigation: NavigationItem[] = [
  {
    label: "Dashboard",
    icon: DashboardOutlinedIcon,
    href: (workspaceId) => `/w/${workspaceId}/dashboard`,
  },
  {
    label: "Pekerjaan",
    icon: WorkOutlineRoundedIcon,
    disabled: true,
    hint: "Tahap berikutnya",
  },
  {
    label: "Tindak Lanjut",
    icon: EventNoteOutlinedIcon,
    disabled: true,
    hint: "Tahap berikutnya",
  },
  {
    label: "Tugas",
    icon: TaskAltOutlinedIcon,
    disabled: true,
    hint: "Tahap berikutnya",
  },
  {
    label: "Workspace",
    icon: WorkspacesOutlinedIcon,
    disabled: true,
    hint: "Tahap berikutnya",
  },
  {
    label: "Pengaturan",
    icon: SettingsOutlinedIcon,
    disabled: true,
    hint: "Tahap berikutnya",
  },
];
