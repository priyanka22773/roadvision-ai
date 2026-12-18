export interface RoadImage {
  id: number;
  original_name: string;
  width: number;
  height: number;
  created_at: string;
}

export interface Detection {
  class_code: string;
  damage_type: string;
  confidence: number;
  area_ratio: number;
}

export interface Analysis {
  id: number;
  image_id: number;
  severity_score: number;
  severity_level: "none" | "low" | "moderate" | "high";
  created_at: string;
  detections: Detection[];
}
