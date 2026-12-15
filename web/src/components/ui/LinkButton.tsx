"use client";

import Button from "@mui/material/Button";
import type { ButtonProps } from "@mui/material/Button";
import NextLink from "next/link";
import type { ReactNode } from "react";

type LinkButtonProps = ButtonProps<typeof NextLink> & {
  href: string;
  children?: ReactNode;
};

/**
 * MUI buttons are Client Components, so Next.js Link cannot be passed to them
 * from a Server Component. This wrapper keeps the boundary explicit.
 */
export function LinkButton({ href, children, ...props }: LinkButtonProps) {
  return (
    <Button component={NextLink} href={href} {...props}>
      {children}
    </Button>
  );
}
