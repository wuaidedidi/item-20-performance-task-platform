import { DeleteOutlined, EditOutlined, PlusOutlined } from '@ant-design/icons'
import { Button, Card, Form, Input, InputNumber, Modal, Popconfirm, Space, Table, Typography } from 'antd'
import { useEffect, useState } from 'react'
import { boardApi } from '@/api/services'
import { showSuccess } from '@/api/http'

export default function BoardsPage() {
  const [form] = Form.useForm()
  const [rows, setRows] = useState<any[]>([])
  const [overview, setOverview] = useState<any[]>([])
  const [open, setOpen] = useState(false)
  const [current, setCurrent] = useState<any>(null)

  const load = async () => {
    const [boards, boardOverview] = await Promise.all([boardApi.list(), boardApi.overview()])
    setRows(boards)
    setOverview(boardOverview)
  }

  useEffect(() => {
    load()
  }, [])

  const submit = async () => {
    const values = await form.validateFields()
    if (current) {
      await boardApi.update(current.id, values)
      showSuccess('看板已更新')
    } else {
      await boardApi.create(values)
      showSuccess('看板已创建')
    }
    setOpen(false)
    load()
  }

  return (
    <div className="page-stack">
      <Card className="content-card">
        <div className="page-toolbar">
          <div>
            <Typography.Title level={3}>任务看板</Typography.Title>
            <Typography.Text type="secondary">维护项目看板，并按任务状态查看交付流动情况。</Typography.Text>
          </div>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setCurrent(null)
              form.resetFields()
              form.setFieldsValue({ board_type: 'delivery', order_index: 1 })
              setOpen(true)
            }}
          >
            新建看板
          </Button>
        </div>
        <div className="board-strip">
          {overview.map((item) => (
            <div className="board-status-card" key={item.status}>
              <span>{item.status}</span>
              <strong>{item.count}</strong>
            </div>
          ))}
        </div>
        <Table
          rowKey="id"
          dataSource={rows}
          scroll={{ x: 900 }}
          columns={[
            { title: '看板名称', dataIndex: 'board_name', width: 220 },
            { title: '类型', dataIndex: 'board_type', width: 140 },
            { title: '说明', dataIndex: 'description', ellipsis: true },
            { title: '排序', dataIndex: 'order_index', width: 100 },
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
                  <Popconfirm title="确认删除该看板？" okText="删除" cancelText="取消" onConfirm={async () => { await boardApi.delete(record.id); showSuccess('看板已删除'); load() }}>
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
      </Card>
      <Modal title={current ? '编辑看板' : '新建看板'} open={open} onOk={submit} onCancel={() => setOpen(false)} destroyOnClose>
        <Form form={form} layout="vertical" requiredMark>
          <Form.Item label="看板名称" name="board_name" rules={[{ required: true, message: '请输入看板名称' }]}>
            <Input placeholder="请输入看板名称" />
          </Form.Item>
          <Form.Item label="看板类型" name="board_type" rules={[{ required: true, message: '请输入看板类型' }]}>
            <Input placeholder="例如：delivery" />
          </Form.Item>
          <Form.Item label="排序" name="order_index">
            <InputNumber min={0} max={999} className="full-control" />
          </Form.Item>
          <Form.Item label="说明" name="description">
            <Input.TextArea rows={3} placeholder="请输入看板说明" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
