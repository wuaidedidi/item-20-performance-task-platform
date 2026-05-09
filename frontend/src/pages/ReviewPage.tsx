import { CheckOutlined, CloseOutlined, ReloadOutlined } from '@ant-design/icons'
import { Button, Card, Form, Input, Modal, Space, Table, Tag, Typography } from 'antd'
import { useEffect, useState } from 'react'
import { reviewApi } from '@/api/services'
import { showSuccess } from '@/api/http'
import { statusColors, statusNames } from '@/lib/dicts'

export default function ReviewPage() {
  const [form] = Form.useForm()
  const [rows, setRows] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [rejectOpen, setRejectOpen] = useState(false)
  const [current, setCurrent] = useState<any>(null)

  const load = async () => {
    setLoading(true)
    try {
      setRows(await reviewApi.pending())
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const approve = async (record: any) => {
    await reviewApi.review(record.id, { action: 'approve', reason: '审核通过，绩效分已自动结算。' })
    showSuccess('审核通过，绩效分已结算')
    load()
  }

  const reject = async () => {
    const values = await form.validateFields()
    await reviewApi.review(current.id, { action: 'reject', reason: values.reason })
    showSuccess('任务已驳回')
    setRejectOpen(false)
    load()
  }

  return (
    <div className="page-stack">
      <Card className="content-card">
        <div className="page-toolbar">
          <div>
            <Typography.Title level={3}>审核流转</Typography.Title>
            <Typography.Text type="secondary">处理成员提交的任务，审核通过自动生成绩效分，驳回会记录原因并影响评分。</Typography.Text>
          </div>
          <Button icon={<ReloadOutlined />} onClick={load}>
            刷新
          </Button>
        </div>
        <Table
          rowKey="id"
          loading={loading}
          dataSource={rows}
          scroll={{ x: 900 }}
          columns={[
            { title: '任务名称', dataIndex: 'title', width: 280, ellipsis: true },
            { title: '执行成员', dataIndex: 'assignee_name', width: 130 },
            { title: '审核人员', dataIndex: 'reviewer_name', width: 130 },
            { title: '截止日期', dataIndex: 'due_date', width: 130 },
            { title: '状态', dataIndex: 'status', width: 120, render: (value) => <Tag color={statusColors[value]}>{statusNames[value]}</Tag> },
            {
              title: '操作',
              fixed: 'right',
              width: 220,
              render: (_, record) => (
                <Space>
                  <Button type="primary" icon={<CheckOutlined />} onClick={() => approve(record)}>
                    通过
                  </Button>
                  <Button
                    danger
                    icon={<CloseOutlined />}
                    onClick={() => {
                      setCurrent(record)
                      form.resetFields()
                      setRejectOpen(true)
                    }}
                  >
                    驳回
                  </Button>
                </Space>
              ),
            },
          ]}
          pagination={{ showTotal: (total) => `共 ${total} 条`, showSizeChanger: true }}
        />
      </Card>
      <Modal title="填写驳回原因" open={rejectOpen} onOk={reject} onCancel={() => setRejectOpen(false)} destroyOnClose>
        <Form form={form} layout="vertical" requiredMark>
          <Form.Item label="驳回原因" name="reason" rules={[{ required: true, message: '请输入驳回原因' }]}>
            <Input.TextArea rows={4} placeholder="请给出明确的驳回原因，便于成员修正" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
