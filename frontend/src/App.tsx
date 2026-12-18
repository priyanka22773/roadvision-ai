import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import CircularProgress from "@mui/material/CircularProgress";
import { useAuth } from "./auth/AuthContext";
import Layout from "./components/Layout";
import DashboardPage from "./pages/DashboardPage";
import DetectPage from "./pages/DetectPage";
import HistoryPage from "./pages/HistoryPage";
import LoginPage from "./pages/LoginPage";
import ResultPage from "./pages/ResultPage";

export default function App() {
  const { email, loading } = useAuth();
  if (loading) return <CircularProgress sx={{ m: 4 }} aria-label="Loading" />;
  if (!email) return <LoginPage />;
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<DashboardPage />} />
          <Route path="detect" element={<DetectPage />} />
          <Route path="history" element={<HistoryPage />} />
          <Route path="results/:id" element={<ResultPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
