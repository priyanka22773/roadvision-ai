import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import MenuItem from "@mui/material/MenuItem";
import Paper from "@mui/material/Paper";
import Table from "@mui/material/Table";
import TableBody from "@mui/material/TableBody";
import TableCell from "@mui/material/TableCell";
import TableHead from "@mui/material/TableHead";
import TableRow from "@mui/material/TableRow";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import * as api from "../api/client";
import type { Analysis, RoadImage } from "../api/types";
import SeverityChip from "../components/SeverityChip";

export default function HistoryPage() {
  const navigate = useNavigate();
  const [images, setImages] = useState<RoadImage[] | null>(null);
  const [analyses, setAnalyses] = useState<Map<number, Analysis>>(new Map());
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("all");
  const [damage, setDamage] = useState("all");

  useEffect(() => {
    Promise.all([api.listImages(), api.listAnalyses()])
      .then(([imgs, ans]) => {
        setImages(imgs);
        setAnalyses(new Map(ans.map((a) => [a.image_id, a])));
      })
      .catch((e) => setError(e.message));
  }, []);

  const rows = useMemo(
    () =>
      (images ?? []).filter((img) => {
        const a = analyses.get(img.id);
        if (search && !img.original_name.toLowerCase().includes(search.toLowerCase())) return false;
        if (severity === "none-yet" ? a : severity !== "all" && a?.severity_level !== severity) return false;
        if (damage !== "all" && !a?.detections.some((d) => d.class_code === damage)) return false;
        return true;
      }),
    [images, analyses, search, severity, damage],
  );

  if (error) return <Alert severity="error">{error}</Alert>;

  return (
    <Box>
      <Typography variant="h2" gutterBottom>History</Typography>
      <Box sx={{ display: "flex", flexWrap: "wrap", gap: 2, mb: 2 }}>
        <TextField size="small" label="Search by file name" value={search} onChange={(e) => setSearch(e.target.value)} />
        <TextField size="small" select label="Severity" value={severity} onChange={(e) => setSeverity(e.target.value)} sx={{ minWidth: 160 }}>
          <MenuItem value="all">All</MenuItem>
          <MenuItem value="high">High</MenuItem>
          <MenuItem value="moderate">Moderate</MenuItem>
          <MenuItem value="low">Low</MenuItem>
          <MenuItem value="none">No damage</MenuItem>
          <MenuItem value="none-yet">Not analyzed</MenuItem>
        </TextField>
        <TextField size="small" select label="Damage type" value={damage} onChange={(e) => setDamage(e.target.value)} sx={{ minWidth: 200 }}>
          <MenuItem value="all">All</MenuItem>
          <MenuItem value="D00">Longitudinal crack</MenuItem>
          <MenuItem value="D10">Transverse crack</MenuItem>
          <MenuItem value="D20">Alligator crack</MenuItem>
          <MenuItem value="D40">Pothole</MenuItem>
        </TextField>
      </Box>
      <Paper sx={{ overflowX: "auto" }}>
        <Table size="small">
          <TableHead>
            <TableRow><TableCell>Photo</TableCell><TableCell>Uploaded</TableCell><TableCell>Severity</TableCell><TableCell align="right">Detections</TableCell></TableRow>
          </TableHead>
          <TableBody>
            {rows.map((img) => {
              const a = analyses.get(img.id);
              return (
                <TableRow key={img.id} hover tabIndex={0} sx={{ cursor: "pointer" }} onClick={() => navigate(`/results/${img.id}`)} onKeyDown={(e) => e.key === "Enter" && navigate(`/results/${img.id}`)}>
                  <TableCell>{img.original_name}</TableCell>
                  <TableCell>{new Date(img.created_at).toLocaleString()}</TableCell>
                  <TableCell><SeverityChip level={a?.severity_level ?? null} /></TableCell>
                  <TableCell align="right">{a ? a.detections.length : "–"}</TableCell>
                </TableRow>
              );
            })}
            {images && rows.length === 0 && (
              <TableRow><TableCell colSpan={4}>{images.length === 0 ? "No photos yet. Start with a new analysis." : "No photos match these filters."}</TableCell></TableRow>
            )}
          </TableBody>
        </Table>
      </Paper>
    </Box>
  );
}
