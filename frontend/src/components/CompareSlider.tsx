import { useState } from "react";
import Box from "@mui/material/Box";
import Slider from "@mui/material/Slider";
import Skeleton from "@mui/material/Skeleton";
import Typography from "@mui/material/Typography";
import { useBlobUrl } from "../api/hooks";

/** Slider all the way right shows the detections, all the way left the original. */
export default function CompareSlider({ imageId, hasResult }: { imageId: number; hasResult: boolean }) {
  const [position, setPosition] = useState(100);
  const original = useBlobUrl(`/api/v1/images/${imageId}/file`);
  const annotated = useBlobUrl(hasResult ? `/api/v1/images/${imageId}/annotated` : null);

  if (original.failed) return <Typography color="error">The photo could not be loaded.</Typography>;
  if (!original.url) return <Skeleton variant="rectangular" height={360} />;

  return (
    <Box>
      <Box sx={{ position: "relative", lineHeight: 0, border: 1, borderColor: "divider", bgcolor: "#000" }}>
        <img src={original.url} alt="Original photo" style={{ width: "100%", display: "block" }} />
        {annotated.url && (
          <>
            <img
              src={annotated.url}
              alt="Photo with detected damage outlined"
              style={{ position: "absolute", inset: 0, width: "100%", height: "100%", clipPath: `inset(0 ${100 - position}% 0 0)` }}
            />
            <Box sx={{ position: "absolute", top: 0, bottom: 0, left: `${position}%`, width: 3, ml: "-1.5px", bgcolor: "primary.main" }} />
          </>
        )}
      </Box>
      {annotated.url && (
        <Box sx={{ px: 1, pt: 1 }}>
          <Slider size="small" value={position} min={0} max={100} onChange={(_, v) => setPosition(v as number)} aria-label="Compare original and annotated photo" />
          <Box sx={{ display: "flex", justifyContent: "space-between" }}>
            <Typography variant="body2" color="text.secondary">Original</Typography>
            <Typography variant="body2" color="text.secondary">With detections</Typography>
          </Box>
        </Box>
      )}
    </Box>
  );
}
