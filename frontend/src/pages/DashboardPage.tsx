import { useEffect, useMemo, useState } from "react";
import { Link as RouterLink } from "react-router-dom";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import * as api from "../api/client";
import type { Analysis } from "../api/types";
import { CLASS_COLORS, SEVERITY_COLORS } from "../theme";

const TYPES = [
  { code: "D00", name: "Longitudinal" },
  { code: "D10", name: "Transverse" },
  { code: "D20", name: "Alligator" },
  { code: "D40", name: "Pothole" },
];
const LEVELS = [
  { level: "high", name: "High" },
  { level: "moderate", name: "Moderate" },
  { level: "low", name: "Low" },
  { level: "none", name: "No damage" },
] as const;

function Figure({ value, label }: { value: string | number; label: string }) {
  return (
    <Box sx={{ px: 3, py: 2, flex: "1 1 160px" }}>
      <Typography sx={{ fontFamily: '"Barlow Condensed"', fontWeight: 600, fontSize: "3rem", lineHeight: 1 }}>{value}</Typography>
      <Typography color="text.secondary">{label}</Typography>
    </Box>
  );
}

export default function DashboardPage() {
  const [photos, setPhotos] = useState<number | null>(null);
  const [analyses, setAnalyses] = useState<Analysis[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.listImages(), api.listAnalyses()])
      .then(([imgs, ans]) => { setPhotos(imgs.length); setAnalyses(ans); })
      .catch((e) => setError(e.message));
  }, []);

  const stats = useMemo(() => {
    const detections = analyses.flatMap((a) => a.detections);
    const average = analyses.length ? Math.round(analyses.reduce((s, a) => s + a.severity_score, 0) / analyses.length) : 0;
    return {
      total: detections.length,
      average,
      byType: TYPES.map((t) => ({ name: t.name, color: CLASS_COLORS[t.code], count: detections.filter((d) => d.class_code === t.code).length })),
      bySeverity: LEVELS.map((l) => ({ name: l.name, color: SEVERITY_COLORS[l.level], count: analyses.filter((a) => a.severity_level === l.level).length })),
    };
  }, [analyses]);

  if (error) return <Alert severity="error">{error}</Alert>;
  if (photos === null) return null;

  if (photos === 0) {
    return (
      <Box>
        <Typography variant="h1" gutterBottom>No photos yet</Typography>
        <Typography color="text.secondary" sx={{ mb: 3 }}>Upload a road photo and the dashboard will fill in.</Typography>
        <Button variant="contained" component={RouterLink} to="/detect">Start a new analysis</Button>
      </Box>
    );
  }

  return (
    <Box sx={{ display: "grid", gap: 3 }}>
      <Typography variant="h2">Dashboard</Typography>
      <Paper sx={{ display: "flex", flexWrap: "wrap", "& > *:not(:last-child)": { borderRight: { sm: 1 }, borderColor: "divider" } }}>
        <Figure value={photos} label="Photos uploaded" />
        <Figure value={analyses.length} label="Photos analyzed" />
        <Figure value={stats.total} label="Damage found" />
        <Figure value={`${stats.average}`} label="Average severity score" />
      </Paper>
      <Box sx={{ display: "grid", gap: 3, gridTemplateColumns: { xs: "1fr", md: "1fr 1fr" } }}>
        {[
          { title: "Damage found by type", data: stats.byType },
          { title: "Photos by severity", data: stats.bySeverity },
        ].map((chart) => (
          <Paper key={chart.title} sx={{ p: 2.5 }}>
            <Typography variant="h3" sx={{ mb: 1 }}>{chart.title}</Typography>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={chart.data} margin={{ left: -20 }}>
                <XAxis dataKey="name" tickLine={false} />
                <YAxis allowDecimals={false} tickLine={false} axisLine={false} />
                <Tooltip cursor={{ fill: "#0000000d" }} />
                <Bar dataKey="count" name="Count">
                  {chart.data.map((d) => <Cell key={d.name} fill={d.color} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        ))}
      </Box>
    </Box>
  );
}
