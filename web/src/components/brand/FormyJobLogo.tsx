import Image from "next/image";

type FormyJobLogoProps = {
  variant?: "light" | "dark";
  width?: number;
};

const symbolSources = {
  light: "/brand/formyjob-symbol.svg",
  dark: "/brand/formyjob-symbol-dark.svg",
} as const;

export function FormyJobLogo({
  variant = "light",
  width = 180,
}: FormyJobLogoProps) {
  const height = width / 4.8;

  return (
    <span
      role="img"
      aria-label="FormyJob"
      style={{
        display: "inline-flex",
        width,
        height,
        alignItems: "center",
        gap: height * 0.16,
        whiteSpace: "nowrap",
      }}
    >
      <Image
        src={symbolSources[variant]}
        alt=""
        width={100}
        height={100}
        style={{ display: "block", width: height, height, flexShrink: 0 }}
      />
      <span
        style={{
          color: variant === "light" ? "#082B65" : "#FFFFFF",
          fontFamily: '"Plus Jakarta Sans Variable", "Plus Jakarta Sans", sans-serif',
          fontSize: height * 0.64,
          fontWeight: 700,
          letterSpacing: "-0.045em",
          lineHeight: 1,
        }}
      >
        FormyJob
      </span>
    </span>
  );
}
