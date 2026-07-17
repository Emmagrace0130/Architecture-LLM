export interface CodeReference {
  code_family: string;
  section: string;
  description: string;
}

export interface ComplianceFinding {
  id: string;
  category: string;
  status: string; // pass | fail | warning | info | not_evaluated
  title: string;
  detail: string;
  reference?: CodeReference | null;
  values: Record<string, unknown>;
}

export interface OccupantLoadItem {
  program_id: string;
  name: string;
  factor_key: string;
  factor_sf_per_occupant: number;
  area_sf: number;
  occupant_load: number;
}

export interface ComplianceReport {
  project_name: string;
  jurisdiction?: string | null;
  occupancy_group: string;
  total_occupant_load: number;
  occupant_load_breakdown: OccupantLoadItem[];
  findings: ComplianceFinding[];
  summary: Record<string, number>;
  not_evaluated: string[];
  disclaimers: string[];
}
