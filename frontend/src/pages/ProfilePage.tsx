import { LockOutlined, SaveOutlined, UserOutlined } from '@ant-design/icons'
import { Button, Card, Form, Input, Tabs, Typography } from 'antd'
import { authApi } from '@/api/services'
import { showSuccess } from '@/api/http'
import { roleNames } from '@/lib/dicts'
import { useAuthStore } from '@/store/authStore'

export default function ProfilePage() {
  const { user, setUser } = useAuthStore()
  const [profileForm] = Form.useForm()
  const [passwordForm] = Form.useForm()

  const saveProfile = async () => {
    const values = await profileForm.validateFields()
    const nextUser = await authApi.updateMe(values)
    setUser(nextUser)
    showSuccess('个人资料已更新')
  }

  const savePassword = async () => {
    const values = await passwordForm.validateFields()
    await authApi.updatePassword(values)
    passwordForm.resetFields()
    showSuccess('密码已更新')
  }

  return (
    <div className="page-stack">
      <Card className="content-card profile-card">
        <Typography.Title level={3}>个人中心</Typography.Title>
        <Typography.Text type="secondary">维护个人展示信息，资料更新后会同步到右上角账号区域。</Typography.Text>
        <Tabs
          className="profile-tabs"
          items={[
            {
              key: 'profile',
              label: '基础资料',
              children: (
                <Form
                  form={profileForm}
                  layout="vertical"
                  requiredMark
                  initialValues={{
                    display_name: user?.display_name,
                    email: user?.email,
                    phone: user?.phone,
                    role: roleNames[user?.role || 'member'],
                  }}
                  className="profile-form"
                >
                  <div className="profile-grid">
                    <Form.Item label="显示名称" name="display_name" rules={[{ required: true, message: '请输入显示名称' }]}>
                      <Input prefix={<UserOutlined />} placeholder="请输入显示名称" />
                    </Form.Item>
                    <Form.Item label="角色" name="role">
                      <Input disabled />
                    </Form.Item>
                    <Form.Item
                      label="邮箱"
                      name="email"
                      rules={[{ type: 'email', message: '请输入正确的邮箱格式' }]}
                    >
                      <Input placeholder="可选" />
                    </Form.Item>
                    <Form.Item
                      label="手机号"
                      name="phone"
                      rules={[{ pattern: /^$|^1[3-9]\d{9}$/, message: '请输入正确的手机号' }]}
                    >
                      <Input placeholder="可选" />
                    </Form.Item>
                  </div>
                  <Button type="primary" icon={<SaveOutlined />} onClick={saveProfile}>
                    保存资料
                  </Button>
                </Form>
              ),
            },
            {
              key: 'password',
              label: '修改密码',
              children: (
                <Form form={passwordForm} layout="vertical" requiredMark className="password-form">
                  <Form.Item label="原密码" name="old_password" rules={[{ required: true, message: '请输入原密码' }, { min: 6, message: '密码至少 6 个字符' }]}>
                    <Input.Password prefix={<LockOutlined />} placeholder="请输入原密码" />
                  </Form.Item>
                  <Form.Item label="新密码" name="new_password" rules={[{ required: true, message: '请输入新密码' }, { min: 6, message: '密码至少 6 个字符' }]}>
                    <Input.Password prefix={<LockOutlined />} placeholder="请输入新密码" />
                  </Form.Item>
                  <Button type="primary" icon={<SaveOutlined />} onClick={savePassword}>
                    更新密码
                  </Button>
                </Form>
              ),
            },
          ]}
        />
      </Card>
    </div>
  )
}
