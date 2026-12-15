"use client";

import Button from "@mui/material/Button";

import { StatePanel } from "@/components/ui/StatePanel";

export default function WorkspaceError({ reset }: { reset: () => void }) {
  return (
    <StatePanel
      variant="error"
      title="Preview workspace tidak dapat dimuat"
      description="Coba muat ulang halaman. Tidak ada data produksi yang diakses."
      minHeight={360}
      action={
        <Button variant="contained" onClick={reset}>
          Coba lagi
        </Button>
      }
    />
  );
}
