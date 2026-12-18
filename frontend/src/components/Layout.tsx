import { NavLink, Outlet } from "react-router-dom";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import { useAuth } from "../auth/AuthContext";

const NAV = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/detect", label: "New analysis" },
  { to: "/history", label: "History" },
];

export default function Layout() {
  const { email, signOut } = useAuth();
  return (
    <Box>
      <Box component="header" sx={{ bgcolor: "secondary.main", color: "#fff", borderBottom: "5px double #F2B705" }}>
        <Container maxWidth="lg" sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 1, py: 1 }}>
          <Typography sx={{ fontFamily: '"Barlow Condensed"', fontWeight: 600, fontSize: "1.5rem", mr: 3 }}>RoadVision AI</Typography>
          <Box component="nav" aria-label="Main" sx={{ display: "flex", flexWrap: "wrap", flexGrow: 1 }}>
            {NAV.map((n) => (
              <Button key={n.to} component={NavLink} to={n.to} end={n.end} sx={{ color: "#fff", "&.active": { color: "primary.main" } }}>
                {n.label}
              </Button>
            ))}
          </Box>
          <Typography variant="body2" sx={{ opacity: 0.8 }}>{email}</Typography>
          <Button onClick={signOut} sx={{ color: "#fff" }}>Sign out</Button>
        </Container>
      </Box>
      <Container component="main" maxWidth="lg" sx={{ py: 4 }}>
        <Outlet />
      </Container>
    </Box>
  );
}
