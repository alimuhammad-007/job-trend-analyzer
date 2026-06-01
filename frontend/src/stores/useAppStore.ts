/**
 * src/stores/useAppStore.ts
 * ──────────────────────────
 * Global Zustand store for cross-page state.
 *
 * TanStack Query handles server state (cached API data).
 * This store handles client-only state: filters, sidebar, theme, etc.
 */

import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface AppState {
  // ── UI ──────────────────────────────────────────────────────────────────
  sidebarOpen:     boolean
  theme:           'dark' | 'light'
  setSidebarOpen:  (open: boolean) => void
  toggleSidebar:   () => void
  setTheme:        (theme: 'dark' | 'light') => void

  // ── Global job filters ──────────────────────────────────────────────────
  selectedCountry: string | null
  selectedSource:  string | null
  remoteOnly:      boolean
  setCountry:      (country: string | null) => void
  setSource:       (source: string | null) => void
  setRemoteOnly:   (v: boolean) => void
  resetFilters:    () => void

  // ── Skill comparison selection ──────────────────────────────────────────
  comparedSkills:  string[]
  addSkillToCompare:    (skill: string) => void
  removeSkillFromCompare: (skill: string) => void
  clearComparedSkills:  () => void

  // ── Career advisor session ──────────────────────────────────────────────
  advisorSkills:   string[]
  advisorRole:     string
  setAdvisorSkills: (skills: string[]) => void
  setAdvisorRole:   (role: string) => void
}

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      // ── UI ───────────────────────────────────────────────────────────────
      sidebarOpen:    true,
      theme:          'dark',
      setSidebarOpen: (open) => set({ sidebarOpen: open }),
      toggleSidebar:  () => set({ sidebarOpen: !get().sidebarOpen }),
      setTheme:       (theme) => {
        set({ theme })
        document.documentElement.classList.toggle('dark', theme === 'dark')
      },

      // ── Filters ──────────────────────────────────────────────────────────
      selectedCountry: null,
      selectedSource:  null,
      remoteOnly:      false,
      setCountry:     (country) => set({ selectedCountry: country }),
      setSource:      (source) => set({ selectedSource: source }),
      setRemoteOnly:  (v) => set({ remoteOnly: v }),
      resetFilters:   () => set({ selectedCountry: null, selectedSource: null, remoteOnly: false }),

      // ── Skill compare ─────────────────────────────────────────────────────
      comparedSkills: [],
      addSkillToCompare: (skill) =>
        set((s) => ({
          comparedSkills: s.comparedSkills.includes(skill) || s.comparedSkills.length >= 5
            ? s.comparedSkills
            : [...s.comparedSkills, skill],
        })),
      removeSkillFromCompare: (skill) =>
        set((s) => ({ comparedSkills: s.comparedSkills.filter((x) => x !== skill) })),
      clearComparedSkills: () => set({ comparedSkills: [] }),

      // ── Advisor ───────────────────────────────────────────────────────────
      advisorSkills: [],
      advisorRole:   '',
      setAdvisorSkills: (skills) => set({ advisorSkills: skills }),
      setAdvisorRole:   (role) => set({ advisorRole: role }),
    }),
    {
      name: 'job-analyzer-store',
      partialize: (state) => ({
        theme:         state.theme,
        comparedSkills: state.comparedSkills,
        advisorSkills: state.advisorSkills,
        advisorRole:   state.advisorRole,
      }),
    }
  )
)
