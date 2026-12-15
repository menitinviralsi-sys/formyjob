import { AppShell } from "@/components/app-shell/AppShell";
import { StatePanel } from "@/components/ui/StatePanel";

export default function WorkspacesLoading() {
  return (
    <AppShell workspaceId="11111111-1111-1111-1111-111111111111">
      <StatePanel
        variant="loading"
        title="Menyiapkan daftar workspace"
        description="Memuat data demonstrasi workspace."
        minHeight={360}
      />
    </AppShell>
  );
}
