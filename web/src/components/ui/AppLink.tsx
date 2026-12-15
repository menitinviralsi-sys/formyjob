"use client";

import Link from "@mui/material/Link";
import type { LinkProps as MuiLinkProps } from "@mui/material/Link";
import NextLink from "next/link";
import type { ReactNode } from "react";

type AppLinkProps = MuiLinkProps<typeof NextLink> & {
  href: string;
  children?: ReactNode;
};

/**
 * MUI Link is a Client Component, so Next.js Link cannot be passed to it from
 * a Server Component. This wrapper keeps the boundary explicit.
 */
export function AppLink({ href, children, ...props }: AppLinkProps) {
  return (
    <Link component={NextLink} href={href} {...props}>
      {children}
    </Link>
  );
}
