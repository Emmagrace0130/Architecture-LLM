export interface ProjectBrief {
  project_name: string;
  jurisdiction?: string | null;
  building_type: string;
  occupancy_candidates: string[];
  stories: number;
  target_area_sf: number;
  construction_type_candidate?: string | null;
  program: string[];
  site_constraints: string[];
  design_preferences: string[];
}

export interface SpaceRequirement {
  id: string;
  name: string;
  count: number;
  target_area_sf: number;
  min_width_ft?: number | null;
  occupancy?: string | null;
  accessible: boolean;
  department?: string | null;
}

export interface SpaceProgram {
  spaces: SpaceRequirement[];
}

export interface AdjacencyRelationship {
  source: string;
  target: string;
  type: string;
  weight: number;
}

export interface AdjacencyGraph {
  relationships: AdjacencyRelationship[];
}

export interface ValidationWarning {
  room_id?: string | null;
  program_id?: string | null;
  severity: string;
  check: string;
  message: string;
}

export interface LayoutValidation {
  ok: boolean;
  warnings: ValidationWarning[];
  total_area_sf: number;
  target_area_sf: number;
}

export interface LayoutResponse {
  geometry: unknown;
  validation: LayoutValidation;
  svg: string;
}
