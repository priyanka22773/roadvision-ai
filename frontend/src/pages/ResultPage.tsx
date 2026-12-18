import { Link as RouterLink, useParams } from "react-router-dom";
import Link from "@mui/material/Link";
import Typography from "@mui/material/Typography";
import ResultView from "../components/ResultView";

export default function ResultPage() {
  const id = Number(useParams().id);
  return (
    <>
      <Link component={RouterLink} to="/history" underline="hover">Back to history</Link>
      <Typography variant="h2" sx={{ my: 2 }}>Photo {id}</Typography>
      {Number.isInteger(id) ? <ResultView imageId={id} /> : <Typography>That photo does not exist.</Typography>}
    </>
  );
}
