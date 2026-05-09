import type { AxiosRequestConfig } from 'axios'
import { http } from './http'

const client = {
  get: <T = any>(url: string, config?: AxiosRequestConfig) => http.get<any, T>(url, config),
  post: <T = any>(url: string, data?: unknown, config?: AxiosRequestConfig) => http.post<any, T>(url, data, config),
  put: <T = any>(url: string, data?: unknown, config?: AxiosRequestConfig) => http.put<any, T>(url, data, config),
  delete: <T = any>(url: string, config?: AxiosRequestConfig) => http.delete<any, T>(url, config),
}

export type User = {
  id: number
  username: string
  display_name: string
  email?: string
  phone?: string
  role: 'admin' | 'leader' | 'member' | 'reviewer'
  status: string
}

export type Task = {
  id: number
  title: string
  description?: string
  priority: string
  status: string
  review_status: string
  creator_id: number
  assignee_id: number
  reviewer_id?: number
  board_id?: number
  due_date?: string
  completed_at?: string
  estimated_points: number
  actual_points: number
  delay_reason?: string
  rejection_reason?: string
  creator_name?: string
  assignee_name?: string
  reviewer_name?: string
  board_name?: string
  target_count: number
  comment_count: number
  score_total: number
}

export const authApi = {
  login: (data: { username: string; password: string }) => client.post<{ access_token: string; token_type: string }>('/auth/login', data),
  register: (data: { username: string; display_name: string; password: string; email?: string; phone?: string }) =>
    client.post<User>('/auth/register', data),
  me: () => client.get<User>('/auth/me'),
  updateMe: (data: { display_name: string; email?: string; phone?: string }) => client.put<User>('/auth/me', data),
  updatePassword: (data: { old_password: string; new_password: string }) => client.put('/auth/me/password', data),
}

export const userApi = {
  select: (role?: string) => client.get<User[]>('/users/select', { params: { role } }),
}

export const dashboardApi = {
  summary: () => client.get<any>('/dashboard/summary'),
}

export const taskApi = {
  list: (params?: Record<string, unknown>) => client.get<{ items: Task[]; total: number; page: number; pageSize: number }>('/tasks', { params }),
  create: (data: Record<string, unknown>) => client.post<Task>('/tasks', data),
  update: (id: number, data: Record<string, unknown>) => client.put<Task>(`/tasks/${id}`, data),
  submit: (id: number, completion_note?: string) => client.post<Task>(`/tasks/${id}/submit`, { completion_note }),
  review: (id: number, data: { action: 'approve' | 'reject'; reason?: string }) => client.post<Task>(`/tasks/${id}/review`, data),
  delay: (id: number, reason: string) => client.post<Task>(`/tasks/${id}/delay`, { reason }),
  targets: (id: number) => client.get<any[]>(`/tasks/${id}/targets`),
  addTarget: (data: Record<string, unknown>) => client.post('/tasks/targets', data),
  updateTarget: (id: number, data: Record<string, unknown>) => client.put(`/tasks/targets/${id}`, data),
  deleteTarget: (id: number) => client.delete(`/tasks/targets/${id}`),
  comments: (id: number) => client.get<any[]>(`/tasks/${id}/comments`),
  addComment: (id: number, content: string) => client.post(`/tasks/${id}/comments`, { task_id: id, content }),
  deleteComment: (id: number) => client.delete(`/tasks/comments/${id}`),
  reviews: (id: number) => client.get<any[]>(`/tasks/${id}/reviews`),
}

export const ruleApi = {
  list: () => client.get<any[]>('/rules'),
  create: (data: Record<string, unknown>) => client.post('/rules', data),
  update: (id: number, data: Record<string, unknown>) => client.put(`/rules/${id}`, data),
  delete: (id: number) => client.delete(`/rules/${id}`),
}

export const boardApi = {
  list: () => client.get<any[]>('/boards'),
  overview: () => client.get<any[]>('/boards/overview'),
  create: (data: Record<string, unknown>) => client.post('/boards', data),
  update: (id: number, data: Record<string, unknown>) => client.put(`/boards/${id}`, data),
  delete: (id: number) => client.delete(`/boards/${id}`),
}

export const reviewApi = {
  pending: () => client.get<any[]>('/reviews/pending'),
  review: (id: number, data: { action: 'approve' | 'reject'; reason?: string }) => client.post(`/reviews/${id}`, data),
}

export const scoreApi = {
  list: (params?: Record<string, unknown>) => client.get<any[]>('/scores', { params }),
}

export const reportApi = {
  list: () => client.get<any[]>('/reports'),
  create: (data: Record<string, unknown>) => client.post('/reports', data),
}
