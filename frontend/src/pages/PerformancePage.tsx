import { DeleteOutlined, EditOutlined, PlusOutlined } from '@ant-design/icons'
import { Button, Card, Form, Input, InputNumber, Modal, Popconfirm, Space, Switch, Table, Tabs, Tag, Typography } from 'antd'
import { useEffect, useState } from 'react'
import dayjs from 'dayjs'
import { ruleApi, scoreApi } from '@/api/services'
import { showSuccess } from '@/api/http'

export default function PerformancePage() {
  const [form] = Form.useForm()
  const [rules, setRules] = useState<any[]>([])
  const [scores, setScores] = useState<any[]>([])
  const [open, setOpen] = useState(false)
  const [current, setCurrent] = useState<any>(null)

  const load = async () => {
    const [ruleRows, scoreRows] = await Promise.all([ruleApi.list(), scoreApi.list()])
    setRules(ruleRows)
    setScores(scoreRows)
  }

  useEffect(() => {
    load()
  }, [])

  const openCreate = () => {
    setCurrent(null)
    form.resetFields()
    form.setFieldsValue({ rule_type: 'base', base_score: 10, delay_penalty: 3, rejection_penalty: 5, bonus_per_day: 1, enabled: true })
    setOpen(true)
  }

  const submitRule = async () => {
    const values = await form.validateFields()
    if (current) {
      await ruleApi.update(current.id, values)
      showSuccess('规则已更新')
    } else {
      await ruleApi.create(values)
      showSuccess('规则已创建')
    }
    setOpen(false)
    load()
  }

  return (
    <div className="page-stack">
      <Card className="content-card">
        <div className="page-toolbar">
          <div>
            <Typography.Title level={3}>绩效规则与评分记录</Typography.Title>
            <Typography.Text type="secondary">维护基础分、延期扣分、驳回扣分和提前完成奖励，审核通过时自动结算。</Typography.Text>
          </div>
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
            新建规则
          </Button>
        </div>
        <Tabs
          items={[
            {
              key: 'rules',
              label: '规则管理',
              children: (
                <Table
                  rowKey="id"
                  dataSource={rules}
                  scroll={{ x: 1080 }}
                  columns={[
                    { title: '规则名称', dataIndex: 'rule_name', width: 200, ellipsis: true },
                    { title: '类型', dataIndex: 'rule_type', width: 120 },
                    { title: '基础分', dataIndex: 'base_score', width: 100 },
                    { title: '延期扣分', dataIndex: 'delay_penalty', width: 110 },
                    { title: '驳回扣分', dataIndex: 'rejection_penalty', width: 110 },
                    { title: '提前奖励/天', dataIndex: 'bonus_per_day', width: 130 },
                    { title: '状态', dataIndex: 'enabled', width: 100, render: (v) => <Tag color={v ? 'success' : 'default'}>{v ? '启用' : '停用'}</Tag> },
                    {
                      title: '操作',
                      fixed: 'right',
                      width: 180,
                      render: (_, record) => (
                        <Space>
                          <Button
                            size="small"
                            icon={<EditOutlined />}
                            onClick={() => {
                              setCurrent(record)
                              form.setFieldsValue(record)
                              setOpen(true)
                            }}
                          >
                            编辑
                          </Button>
                          <Popconfirm title="确认删除该规则？" okText="删除" cancelText="取消" onConfirm={async () => { await ruleApi.delete(record.id); showSuccess('规则已删除'); load() }}>
                            <Button size="small" danger icon={<DeleteOutlined />}>
                              删除
                            </Button>
                          </Popconfirm>
                        </Space>
                      ),
                    },
                  ]}
                  pagination={{ showTotal: (total) => `共 ${total} 条`, showSizeChanger: true }}
                />
              ),
            },
            {
              key: 'scores',
              label: '评分记录',
              children: (
                <Table
                  rowKey="id"
                  dataSource={scores}
                  scroll={{ x: 1100 }}
                  columns={[
                    { title: '任务', dataIndex: 'task_title', width: 240, ellipsis: true },
                    { title: '成员', dataIndex: 'user_name', width: 120 },
                    { title: '规则', dataIndex: 'rule_name', width: 160 },
                    { title: '分值', dataIndex: 'score_value', width: 100, render: (v) => <Tag color={v >= 0 ? 'success' : 'error'}>{v}</Tag> },
                    { title: '类型', dataIndex: 'score_type', width: 120 },
                    { title: '原因', dataIndex: 'reason', ellipsis: true },
                    { title: '时间', dataIndex: 'created_at', width: 170, render: (v) => dayjs(v).format('YYYY-MM-DD HH:mm') },
                  ]}
                  pagination={{ showTotal: (total) => `共 ${total} 条`, showSizeChanger: true }}
                />
              ),
            },
          ]}
        />
      </Card>

      <Modal title={current ? '编辑绩效规则' : '新建绩效规则'} open={open} onOk={submitRule} onCancel={() => setOpen(false)} width={720} destroyOnClose>
        <Form form={form} layout="vertical" requiredMark>
          <div className="form-grid">
            <Form.Item label="规则名称" name="rule_name" rules={[{ required: true, message: '请输入规则名称' }]}>
              <Input placeholder="例如：标准绩效规则" />
            </Form.Item>
            <Form.Item label="规则类型" name="rule_type" rules={[{ required: true, message: '请输入规则类型' }]}>
              <Input placeholder="例如：base" />
            </Form.Item>
            <Form.Item label="基础分" name="base_score">
              <InputNumber min={0} max={999} className="full-control" />
            </Form.Item>
            <Form.Item label="延期扣分" name="delay_penalty">
              <InputNumber min={0} max={999} className="full-control" />
            </Form.Item>
            <Form.Item label="驳回扣分" name="rejection_penalty">
              <InputNumber min={0} max={999} className="full-control" />
            </Form.Item>
            <Form.Item label="提前奖励/天" name="bonus_per_day">
              <InputNumber min={0} max={999} className="full-control" />
            </Form.Item>
            <Form.Item label="启用状态" name="enabled" valuePropName="checked">
              <Switch checkedChildren="启用" unCheckedChildren="停用" />
            </Form.Item>
          </div>
          <Form.Item label="规则说明" name="description">
            <Input.TextArea rows={3} placeholder="说明此规则的适用场景" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
