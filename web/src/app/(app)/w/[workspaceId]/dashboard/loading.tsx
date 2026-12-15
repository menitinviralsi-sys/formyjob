import { StatePanel } from "@/components/ui/StatePanel";

export default function DashboardLoading() {
  return (
    <StatePanel
      variant="loading"
      title="Memuat dashboard"
      description="Menyiapkan konteks workspace dan status antarmuka."
      minHeight={320}
    />
  );
}
