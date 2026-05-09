import axios from 'axios'
import { App } from 'antd'

const recentMessages = new Set<string>()
let messageApi: ReturnType<typeof App.useApp>['message'] | null = null

export const bindMessageApi = (api: ReturnType<typeof App.useApp>['message']) => {
  messageApi = api
}

export const showError = (message: string) => {
  if (!message || recentMessages.has(message)) return
  recentMessages.add(message)
  window.setTimeout(() => recentMessages.delete(message), 2000)
  messageApi?.error(message)
}

export const showSuccess = (message: string) => {
  if (!message) return
  messageApi?.success(message)
}

export const http = axios.create({
  baseURL: '/api',
  timeout: 12000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

http.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res?.code && res.code !== 200) {
      showError(res.message || '请求失败')
      const error = new Error(res.message || '请求失败') as Error & { _isBusinessError?: boolean }
      error._isBusinessError = true
      return Promise.reject(error)
    }
    return res?.data ?? res
  },
  (error) => {
    if (error?._isBusinessError) return Promise.reject(error)
    const status = error?.response?.status
    const backendMessage = error?.response?.data?.message
    let message = backendMessage || '服务器错误，请稍后重试'
    if (status === 401) {
      message = '登录已过期，请重新登录'
      localStorage.removeItem('access_token')
      window.location.replace('/login')
    } else if (status === 403) {
      message = '当前账号没有权限访问该功能'
    } else if (!error.response) {
      message = '网络错误，请检查网络连接'
    }
    showError(message)
    return Promise.reject(error)
  },
)
