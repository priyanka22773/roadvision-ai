import { createTheme } from "@mui/material/styles";

export const CLASS_COLORS: Record<string, string> = {
  D00: "#00A0FF", // same colours the backend draws on annotated photos
  D10: "#FFC800",
  D20: "#FF8C00",
  D40: "#FF0000",
};
export const SEVERITY_COLORS = { none: "#6B7780", low: "#3C8D5A", moderate: "#B97A00", high: "#C62828" };

export const theme = createTheme({
  palette: {
    background: { default: "#ECEEEF", paper: "#FFFFFF" },
    primary: { main: "#F2B705", contrastText: "#1E262D" },
    secondary: { main: "#2F3B45" },
    text: { primary: "#1E262D", secondary: "#56626C" },
    divider: "#CBD1D5",
  },
  shape: { borderRadius: 3 },
  typography: {
    fontFamily: '"Barlow", system-ui, sans-serif',
    h1: { fontFamily: '"Barlow Condensed", "Barlow", sans-serif', fontWeight: 600, fontSize: "2.4rem", lineHeight: 1.1 },
    h2: { fontWeight: 600, fontSize: "1.4rem" },
    h3: { fontWeight: 600, fontSize: "1.05rem" },
    button: { textTransform: "none", fontWeight: 600 },
  },
  components: {
    MuiPaper: { defaultProps: { variant: "outlined", elevation: 0 } },
    MuiButton: { defaultProps: { disableElevation: true } },
  },
});
