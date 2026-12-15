import Image from "next/image";

type FormyJobLogoProps = {
  variant?: "light" | "dark";
  width?: number;
  priority?: boolean;
};

const logoSources = {
  light: "/brand/formyjob-horizontal-light.png",
  dark: "/brand/formyjob-horizontal-dark.png",
} as const;

export function FormyJobLogo({
  variant = "light",
  width = 180,
  priority = false,
}: FormyJobLogoProps) {
  return (
    <Image
      src={logoSources[variant]}
      alt="FormyJob"
      width={width}
      height={Math.round((width * 2) / 9)}
      priority={priority}
      style={{ display: "block", width, height: "auto" }}
    />
  );
}
