import { StatePanel } from "@/components/ui/StatePanel";

export default function WorkspaceLoading() {
  return (
    <StatePanel
      variant="loading"
      title="Menyiapkan workspace preview"
      description="Memuat navigasi dan data demonstrasi FormyJob."
      minHeight={360}
    />
  );
}
