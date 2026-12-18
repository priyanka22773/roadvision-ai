import { useCallback, useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import Paper from "@mui/material/Paper";
import Table from "@mui/material/Table";
import TableBody from "@mui/material/TableBody";
import TableCell from "@mui/material/TableCell";
import TableHead from "@mui/material/TableHead";
import TableRow from "@mui/material/TableRow";
import Typography from "@mui/material/Typography";
import * as api from "../api/client";
import type { Analysis } from "../api/types";
import { CLASS_COLORS } from "../theme";
import CompareSlider from "./CompareSlider";
import SeverityChip from "./SeverityChip";

export default function ResultView({ imageId }: { imageId: number }) {
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api.getAnalysis(imageId).then(setAnalysis).catch((e) => setError(e.message)).finally(() => setLoading(false));
  }, [imageId]);

  const run = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      setAnalysis(await api.analyze(imageId));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
    } finally {
      setBusy(false);
    }
  }, [imageId]);

  if (loading) return <CircularProgress aria-label="Loading result" />;

  return (
    <Box sx={{ display: "grid", gap: 3, gridTemplateColumns: { xs: "1fr", md: "minmax(0, 3fr) minmax(280px, 2fr)" }, alignItems: "start" }}>
      <CompareSlider imageId={imageId} hasResult={analysis !== null} />
      <Box sx={{ display: "grid", gap: 2 }}>
        {error && <Alert severity="error">{error}</Alert>}
        {!analysis ? (
          <Paper sx={{ p: 2.5 }}>
            <Typography variant="h3" gutterBottom>This photo has not been analyzed</Typography>
            <Button variant="contained" onClick={run} disabled={busy}>{busy ? "Analyzing…" : "Analyze photo"}</Button>
          </Paper>
        ) : (
          <>
            <Paper sx={{ p: 2.5 }}>
              <Typography variant="body2" color="text.secondary">Severity score</Typography>
              <Box sx={{ display: "flex", alignItems: "baseline", gap: 1.5 }}>
                <Typography variant="h1" component="p">{analysis.severity_score}<Typography component="span" color="text.secondary"> / 100</Typography></Typography>
                <SeverityChip level={analysis.severity_level} />
              </Box>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                A screening estimate from damage type and how much of the photo each damage covers. It is not an engineering measurement.
              </Typography>
            </Paper>
            <Paper sx={{ overflowX: "auto" }}>
              {analysis.detections.length === 0 ? (
                <Typography sx={{ p: 2.5 }}>
                  No damage found above the confidence threshold. The model misses about half of real damage, so this does not prove the road is intact.
                </Typography>
              ) : (
                <Table size="small">
                  <TableHead>
                    <TableRow><TableCell>Damage</TableCell><TableCell align="right">Confidence</TableCell><TableCell align="right">Of photo</TableCell></TableRow>
                  </TableHead>
                  <TableBody>
                    {analysis.detections.map((d, i) => (
                      <TableRow key={i}>
                        <TableCell>
                          <Box component="span" sx={{ display: "inline-block", width: 10, height: 10, mr: 1, bgcolor: CLASS_COLORS[d.class_code] }} />
                          {d.damage_type} ({d.class_code})
                        </TableCell>
                        <TableCell align="right">{Math.round(d.confidence * 100)}%</TableCell>
                        <TableCell align="right">{(d.area_ratio * 100).toFixed(1)}%</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </Paper>
            <Button onClick={run} disabled={busy} sx={{ justifySelf: "start" }}>{busy ? "Analyzing…" : "Analyze again"}</Button>
          </>
        )}
      </Box>
    </Box>
  );
}
