import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Project } from "../types/project";

interface ActiveProjectState {
  project: Project | null;
  setProject: (project: Project | null) => void;
}

export const useActiveProject = create<ActiveProjectState>()(
  persist(
    (set) => ({
      project: null,
      setProject: (project) => set({ project }),
    }),
    { name: "baumhaus_active_project" },
  ),
);
