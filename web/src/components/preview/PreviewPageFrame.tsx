import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import type { ReactNode } from "react";

import { PageHeader } from "@/components/ui/PageHeader";
import { PreviewBanner } from "./PreviewBanner";

type PreviewPageFrameProps = {
  eyebrow: string;
  title: string;
  description: string;
  children: ReactNode;
};

export function PreviewPageFrame({
  eyebrow,
  title,
  description,
  children,
}: PreviewPageFrameProps) {
  return (
    <Stack spacing={3}>
      <PageHeader
        eyebrow={eyebrow}
        title={title}
        description={description}
        badge={<Chip label="PREVIEW" color="primary" variant="outlined" />}
      />
      <PreviewBanner />
      <Box>{children}</Box>
    </Stack>
  );
}
