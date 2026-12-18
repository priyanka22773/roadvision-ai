import { useRef, useState, type DragEvent } from "react";
import { useNavigate } from "react-router-dom";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import Typography from "@mui/material/Typography";
import * as api from "../api/client";

const MAX_MB = 10;

export default function DetectPage() {
  const navigate = useNavigate();
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);

  async function handle(file: File | undefined) {
    if (!file) return;
    if (!["image/jpeg", "image/png"].includes(file.type)) return setError("Choose a JPEG or PNG photo.");
    if (file.size > MAX_MB * 1024 * 1024) return setError(`The photo is larger than ${MAX_MB} MB.`);
    setBusy(true);
    setError(null);
    let id: number;
    try {
      id = (await api.uploadImage(file)).id;
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
      setBusy(false);
      return;
    }
    try {
      await api.analyze(id);
    } catch {
      /* the result page offers "Analyze photo" again */
    }
    navigate(`/results/${id}`);
  }

  function drop(e: DragEvent) {
    e.preventDefault();
    setDragging(false);
    void handle(e.dataTransfer.files[0]);
  }

  return (
    <Box sx={{ maxWidth: 640 }}>
      <Typography variant="h2" gutterBottom>New analysis</Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>Upload a JPEG or PNG photo of a road surface, up to {MAX_MB} MB.</Typography>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      <Box
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={drop}
        sx={{ border: "2px dashed", borderColor: dragging ? "primary.main" : "divider", bgcolor: "background.paper", p: 6, textAlign: "center" }}
      >
        {busy ? (
          <Box><CircularProgress size={28} aria-label="Analyzing" /><Typography sx={{ mt: 1 }}>Analyzing photo…</Typography></Box>
        ) : (
          <>
            <Typography sx={{ mb: 2 }}>Drop a photo here</Typography>
            <Button variant="contained" onClick={() => input.current?.click()}>Choose photo</Button>
          </>
        )}
        <input ref={input} type="file" accept="image/jpeg,image/png" hidden onChange={(e) => { void handle(e.target.files?.[0]); e.target.value = ""; }} />
      </Box>
    </Box>
  );
}
