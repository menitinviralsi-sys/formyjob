import { LinkButton } from "@/components/ui/LinkButton";
import { StatePanel } from "@/components/ui/StatePanel";

export default function WorkspaceNotFound() {
  return (
    <StatePanel
      variant="empty"
      title="Konten preview tidak ditemukan"
      description="Workspace atau item yang diminta tidak ada dalam data demonstrasi."
      minHeight={360}
      action={
        <LinkButton href="/workspaces" variant="contained">
          Pilih workspace
        </LinkButton>
      }
    />
  );
}
