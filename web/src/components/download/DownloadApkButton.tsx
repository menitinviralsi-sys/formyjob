"use client";

import DownloadRoundedIcon from "@mui/icons-material/DownloadRounded";
import Button from "@mui/material/Button";
import type { ButtonProps } from "@mui/material/Button";

type DownloadApkButtonProps = Omit<
  ButtonProps<"a">,
  "component" | "href"
> & {
  href?: string;
  label?: string;
};

/**
 * Primary download action.
 *
 * When an active release has a verified Supabase Storage URL, this renders a
 * real anchor. When no release is available, the button is visibly disabled
 * instead of pointing to a placeholder or external fallback.
 */
export function DownloadApkButton({
  href,
  label = "Download APK Terbaru",
  ...props
}: DownloadApkButtonProps) {
  const icon = <DownloadRoundedIcon aria-hidden="true" />;

  if (href) {
    return (
      <Button component="a" href={href} startIcon={icon} {...props}>
        {label}
      </Button>
    );
  }

  const disabledProps = props as unknown as Omit<ButtonProps, "component">;

  return (
    <Button disabled startIcon={icon} {...disabledProps}>
      {label}
    </Button>
  );
}
