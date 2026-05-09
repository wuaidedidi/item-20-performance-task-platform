import {
  AppstoreOutlined,
  AuditOutlined,
  BarChartOutlined,
  CheckCircleOutlined,
  DashboardOutlined,
  LogoutOutlined,
  ProjectOutlined,
  SettingOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { Avatar, Button, Dropdown, Layout, Menu, Space, Tag, Typography } from 'antd'
import type { MenuProps } from 'antd'
import { Outlet, useLocation, useNavigate } from 'react-router-dom'
import { roleNames } from '@/lib/dicts'
import { useAuthStore } from '@/store/authStore'

const { Header, Sider, Content } = Layout

export default function AppLayout() {
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  const items: MenuProps['items'] = [
    { key: '/app/dashboard', icon: <DashboardOutlined />, label: '工作台' },
    { key: '/app/tasks', icon: <CheckCircleOutlined />, label: '任务管理' },
    ...(user?.role === 'admin' || user?.role === 'leader' || user?.role === 'reviewer'
      ? [{ key: '/app/reviews', icon: <AuditOutlined />, label: '审核流转' }]
      : []),
    { key: '/app/performance', icon: <BarChartOutlined />, label: '绩效评分' },
    ...(user?.role === 'admin' || user?.role === 'leader'
      ? [{ key: '/app/boards', icon: <ProjectOutlined />, label: '任务看板' }]
      : []),
    { key: '/app/reports', icon: <AppstoreOutlined />, label: '周期统计' },
    { key: '/app/profile', icon: <SettingOutlined />, label: '个人中心' },
  ]

  const userMenu: MenuProps['items'] = [
    { key: 'profile', icon: <UserOutlined />, label: '个人中心' },
    { type: 'divider' },
    { key: 'logout', icon: <LogoutOutlined />, label: '退出登录' },
  ]

  return (
    <Layout className="app-shell">
      <Sider className="app-sider" width={248} breakpoint="lg" collapsedWidth={0}>
        <div className="brand">
          <div className="brand-mark">绩</div>
          <div>
            <div className="brand-title">绩效协作平台</div>
            <div className="brand-subtitle">目标 · 执行 · 审核 · 积分</div>
          </div>
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={items}
          onClick={({ key }) => navigate(key)}
          className="side-menu"
        />
      </Sider>
      <Layout className="main-layout">
        <Header className="app-header">
          <div>
            <Typography.Title level={4} className="header-title">
              绩效驱动任务协作平台
            </Typography.Title>
            <div className="header-subtitle">用任务闭环沉淀绩效，用目标分解推动交付。</div>
          </div>
          <Dropdown
            menu={{
              items: userMenu,
              onClick: ({ key }) => {
                if (key === 'logout') {
                  logout()
                  navigate('/login', { replace: true })
                } else {
                  navigate('/app/profile')
                }
              },
            }}
            trigger={['click']}
          >
            <Button className="user-button">
              <Space>
                <Avatar size={28} icon={<UserOutlined />} />
                <span>{user?.display_name || user?.username}</span>
                <Tag color="blue">{roleNames[user?.role || 'member']}</Tag>
              </Space>
            </Button>
          </Dropdown>
        </Header>
        <Content className="app-content">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
