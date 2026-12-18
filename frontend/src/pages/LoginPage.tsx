import { useState, type FormEvent } from "react";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Link from "@mui/material/Link";
import Paper from "@mui/material/Paper";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { useAuth } from "../auth/AuthContext";

export default function LoginPage() {
  const { signIn, signUp } = useAuth();
  const [creating, setCreating] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await (creating ? signUp : signIn)(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
      setBusy(false);
    }
  }

  return (
    <Box sx={{ minHeight: "100vh", display: "grid", placeItems: "center", p: 2 }}>
      <Paper component="form" onSubmit={submit} sx={{ p: 4, width: "100%", maxWidth: 400, borderTop: "5px double #F2B705" }}>
        <Typography variant="h1" gutterBottom>RoadVision AI</Typography>
        <Typography color="text.secondary" sx={{ mb: 3 }}>Find cracks and potholes in road photos.</Typography>
        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
        <TextField label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required fullWidth margin="dense" autoComplete="email" />
        <TextField
          label="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required fullWidth margin="dense"
          autoComplete={creating ? "new-password" : "current-password"} helperText={creating ? "At least 8 characters" : undefined}
          slotProps={{ htmlInput: { minLength: creating ? 8 : undefined } }}
        />
        <Button type="submit" variant="contained" fullWidth size="large" disabled={busy} sx={{ mt: 2 }}>
          {creating ? "Create account" : "Sign in"}
        </Button>
        <Typography variant="body2" sx={{ mt: 2 }}>
          {creating ? "Already have an account? " : "New here? "}
          <Link component="button" type="button" onClick={() => { setCreating(!creating); setError(null); }}>
            {creating ? "Sign in" : "Create an account"}
          </Link>
        </Typography>
      </Paper>
    </Box>
  );
}
