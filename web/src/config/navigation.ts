import AccountCircleOutlinedIcon from "@mui/icons-material/AccountCircleOutlined";
import DashboardOutlinedIcon from "@mui/icons-material/DashboardOutlined";
import EventNoteOutlinedIcon from "@mui/icons-material/EventNoteOutlined";
import PeopleAltOutlinedIcon from "@mui/icons-material/PeopleAltOutlined";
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
    href: (workspaceId) => `/w/${workspaceId}/matters`,
  },
  {
    label: "Tindak Lanjut",
    icon: EventNoteOutlinedIcon,
    href: (workspaceId) => `/w/${workspaceId}/follow-ups`,
  },
  {
    label: "Tugas",
    icon: TaskAltOutlinedIcon,
    href: (workspaceId) => `/w/${workspaceId}/tasks`,
  },
  {
    label: "Anggota",
    icon: PeopleAltOutlinedIcon,
    href: (workspaceId) => `/w/${workspaceId}/members`,
  },
  {
    label: "Workspace",
    icon: WorkspacesOutlinedIcon,
    href: () => "/workspaces",
  },
  {
    label: "Profil",
    icon: AccountCircleOutlinedIcon,
    href: (workspaceId) => `/w/${workspaceId}/profile`,
  },
  {
    label: "Pengaturan",
    icon: SettingsOutlinedIcon,
    href: (workspaceId) => `/w/${workspaceId}/settings`,
  },
];
