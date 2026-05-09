import { ArrowRightOutlined, LockOutlined, SafetyCertificateOutlined, TeamOutlined, UserOutlined } from '@ant-design/icons'
import { Button, Form, Input, Space, Statistic, Typography } from 'antd'
import { useNavigate } from 'react-router-dom'
import { authApi } from '@/api/services'
import { showSuccess } from '@/api/http'
import { useAuthStore } from '@/store/authStore'

type LoginForm = {
  username: string
  password: string
}

export default function LoginPage() {
  const [form] = Form.useForm<LoginForm>()
  const navigate = useNavigate()
  const { setUser } = useAuthStore()

  const onFinish = async (values: LoginForm) => {
    const result = await authApi.login(values)
    localStorage.setItem('access_token', result.access_token)
    const user = await authApi.me()
    setUser(user)
    showSuccess('登录成功')
    navigate('/app/dashboard', { replace: true })
  }

  return (
    <div className="login-page">
      <div className="login-card">
        <section className="login-hero">
          <div className="login-badge">团队绩效协作入口</div>
          <Typography.Title className="login-title">让任务交付和绩效积分保持同频</Typography.Title>
          <Typography.Paragraph className="login-desc">
            从任务创建、目标拆解、成员执行到审核结算，帮助团队把每一次协作沉淀为可追踪、可复盘、可激励的绩效记录。
          </Typography.Paragraph>
          <div className="login-metrics">
            <Statistic title="流程节点" value={6} suffix="类" />
            <Statistic title="核心角色" value={4} suffix="种" />
            <Statistic title="看板指标" value={5} suffix="项" />
          </div>
          <div className="login-flow">
            <div>
              <TeamOutlined />
              <span>目标分解</span>
            </div>
            <ArrowRightOutlined />
            <div>
              <SafetyCertificateOutlined />
              <span>审核结算</span>
            </div>
            <ArrowRightOutlined />
            <div>
              <span className="score-dot">分</span>
              <span>绩效沉淀</span>
            </div>
          </div>
        </section>
        <section className="login-form-panel">
          <div className="login-form-inner">
            <Typography.Title level={2}>欢迎登录</Typography.Title>
            <Typography.Paragraph className="form-subtitle">进入团队任务、审核与绩效管理工作台</Typography.Paragraph>
            <Form form={form} layout="vertical" requiredMark onFinish={onFinish}>
              <Form.Item
                label="用户名"
                name="username"
                rules={[
                  { required: true, message: '请输入用户名' },
                  { min: 3, message: '用户名至少 3 个字符' },
                ]}
              >
                <Input prefix={<UserOutlined />} placeholder="请输入用户名" autoComplete="username" />
              </Form.Item>
              <Form.Item
                label="密码"
                name="password"
                rules={[
                  { required: true, message: '请输入密码' },
                  { min: 6, message: '密码至少 6 个字符' },
                ]}
              >
                <Input.Password prefix={<LockOutlined />} placeholder="请输入密码" autoComplete="current-password" />
              </Form.Item>
              <Button type="primary" htmlType="submit" block className="login-submit">
                登录平台
              </Button>
            </Form>
            <div className="login-note">账号由管理员统一分配，新成员可注册后默认进入执行成员角色。</div>
          </div>
        </section>
      </div>
    </div>
  )
}
