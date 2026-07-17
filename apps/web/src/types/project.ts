export interface Project {
  id: string;
  name: string;
  jurisdiction?: string | null;
  building_type?: string | null;
  stories: number;
  target_area_sf?: number | null;
  brief: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ProjectArtifact {
  id: string;
  project_id: string;
  kind: string;
  data: Record<string, unknown>;
  note?: string | null;
  created_at: string;
}

export interface ProjectDetail extends Project {
  artifacts: ProjectArtifact[];
}

export interface ProjectCreate {
  name: string;
  jurisdiction?: string | null;
  building_type?: string | null;
  stories?: number;
  target_area_sf?: number | null;
  brief?: Record<string, unknown>;
}
