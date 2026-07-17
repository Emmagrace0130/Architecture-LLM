import { create } from "zustand";
import type { Project } from "../types/project";

interface ActiveProjectState {
  project: Project | null;
  setProject: (project: Project | null) => void;
}

export const useActiveProject = create<ActiveProjectState>((set) => ({
  project: null,
  setProject: (project) => set({ project }),
}));
