import { create } from 'zustand'
import { authApi, type User } from '@/api/services'

type AuthState = {
  user: User | null
  loading: boolean
  fetchMe: () => Promise<User | null>
  setUser: (user: User | null) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  loading: false,
  setUser: (user) => set({ user }),
  fetchMe: async () => {
    set({ loading: true })
    try {
      const user = await authApi.me()
      set({ user, loading: false })
      return user
    } catch {
      set({ user: null, loading: false })
      return null
    }
  },
  logout: () => {
    localStorage.removeItem('access_token')
    set({ user: null })
  },
}))
