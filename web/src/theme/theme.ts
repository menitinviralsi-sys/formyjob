import { createTheme } from "@mui/material/styles";

export const brandColors = {
  primaryDark: "#082B65",
  primaryBlue: "#155EEF",
  orange: "#FF9500",
  background: "#F8FAFC",
  surface: "#FFFFFF",
  success: "#16A34A",
  warning: "#FF9500",
  error: "#DC2626",
  secondaryText: "#64748B",
  textPrimary: "#14233B",
  divider: "#E2E8F0",
} as const;

export const theme = createTheme({
  palette: {
    mode: "light",
    primary: {
      main: brandColors.primaryBlue,
      dark: brandColors.primaryDark,
      contrastText: brandColors.surface,
    },
    secondary: {
      main: brandColors.primaryDark,
      contrastText: brandColors.surface,
    },
    background: {
      default: brandColors.background,
      paper: brandColors.surface,
    },
    success: {
      main: brandColors.success,
    },
    warning: {
      main: brandColors.warning,
    },
    error: {
      main: brandColors.error,
    },
    text: {
      primary: brandColors.textPrimary,
      secondary: brandColors.secondaryText,
    },
    divider: brandColors.divider,
  },
  typography: {
    fontFamily: '"Plus Jakarta Sans Variable", "Plus Jakarta Sans", sans-serif',
    h1: {
      fontWeight: 700,
      letterSpacing: "-0.035em",
      lineHeight: 1.08,
    },
    h2: {
      fontWeight: 700,
      letterSpacing: "-0.025em",
      lineHeight: 1.15,
    },
    h3: {
      fontWeight: 700,
      letterSpacing: "-0.02em",
    },
    h4: {
      fontWeight: 700,
      letterSpacing: "-0.015em",
    },
    h5: {
      fontWeight: 700,
    },
    h6: {
      fontWeight: 700,
    },
    subtitle1: {
      fontWeight: 600,
    },
    subtitle2: {
      fontWeight: 600,
    },
    button: {
      fontWeight: 600,
      textTransform: "none",
    },
    overline: {
      fontWeight: 700,
      letterSpacing: "0.08em",
    },
  },
  shape: {
    borderRadius: 12,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundColor: brandColors.background,
          color: brandColors.textPrimary,
          WebkitFontSmoothing: "antialiased",
          MozOsxFontSmoothing: "grayscale",
        },
      },
    },
    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },
      styleOverrides: {
        root: {
          minHeight: 42,
          borderRadius: 10,
          paddingInline: 18,
        },
      },
    },
    MuiCard: {
      defaultProps: {
        elevation: 0,
        variant: "outlined",
      },
      styleOverrides: {
        root: {
          borderColor: brandColors.divider,
          borderRadius: 16,
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        rounded: {
          borderRadius: 16,
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 600,
        },
      },
    },
    MuiListItemButton: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          marginBottom: 4,
        },
      },
    },
    MuiLink: {
      defaultProps: {
        underline: "hover",
      },
    },
    MuiToolbar: {
      styleOverrides: {
        root: {
          minHeight: 64,
        },
      },
    },
  },
});
