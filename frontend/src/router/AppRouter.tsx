import { BrowserRouter, Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { Spin } from 'antd'
import { useEffect, useState } from 'react'
import AppMessageBinder from '@/components/AppMessageBinder'
import AppLayout from '@/layouts/AppLayout'
import LoginPage from '@/pages/LoginPage'
import DashboardPage from '@/pages/DashboardPage'
import TasksPage from '@/pages/TasksPage'
import ReviewPage from '@/pages/ReviewPage'
import PerformancePage from '@/pages/PerformancePage'
import BoardsPage from '@/pages/BoardsPage'
import ReportsPage from '@/pages/ReportsPage'
import ProfilePage from '@/pages/ProfilePage'
import { useAuthStore } from '@/store/authStore'

function RequireAuth() {
  const { user, fetchMe } = useAuthStore()
  const [checking, setChecking] = useState(!user)
  const location = useLocation()

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      setChecking(false)
      return
    }
    if (!user) {
      fetchMe().finally(() => setChecking(false))
    } else {
      setChecking(false)
    }
  }, [fetchMe, user])

  if (checking) {
    return (
      <div className="center-screen">
        <Spin size="large" />
      </div>
    )
  }

  if (!localStorage.getItem('access_token')) {
    return <Navigate to="/login" state={{ from: location }} replace />
  }

  return <Outlet />
}

function IndexRedirect() {
  return <Navigate to="/app/dashboard" replace />
}

export default function AppRouter() {
  return (
    <BrowserRouter>
      <AppMessageBinder />
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route element={<RequireAuth />}>
          <Route path="/app" element={<AppLayout />}>
            <Route index element={<IndexRedirect />} />
            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="tasks" element={<TasksPage />} />
            <Route path="reviews" element={<ReviewPage />} />
            <Route path="performance" element={<PerformancePage />} />
            <Route path="boards" element={<BoardsPage />} />
            <Route path="reports" element={<ReportsPage />} />
            <Route path="profile" element={<ProfilePage />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/app/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
