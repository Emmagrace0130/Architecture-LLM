import { create } from "zustand";

interface PendingUnlockState {
  planId: string | null;
  sessionId: string | null;
  set: (planId: string | null, sessionId: string | null) => void;
}

export const usePendingUnlock = create<PendingUnlockState>((set) => ({
  planId: null,
  sessionId: null,
  set: (planId, sessionId) => set({ planId, sessionId }),
}));
