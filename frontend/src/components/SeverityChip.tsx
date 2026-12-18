import Chip from "@mui/material/Chip";
import { SEVERITY_COLORS } from "../theme";

const LABELS = { none: "No damage", low: "Low", moderate: "Moderate", high: "High" };

export default function SeverityChip({ level }: { level: keyof typeof LABELS | null }) {
  if (!level) return <Chip size="small" variant="outlined" label="Not analyzed" />;
  return <Chip size="small" label={LABELS[level]} sx={{ bgcolor: SEVERITY_COLORS[level], color: "#fff", fontWeight: 600 }} />;
}
