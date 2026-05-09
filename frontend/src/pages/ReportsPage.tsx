import { PlusOutlined } from '@ant-design/icons'
import { Button, Card, DatePicker, Form, Input, Modal, Space, Table, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { useEffect, useState } from 'react'
import { reportApi } from '@/api/services'
import { showSuccess } from '@/api/http'

export default function ReportsPage() {
  const [form] = Form.useForm()
  const [rows, setRows] = useState<any[]>([])
  const [open, setOpen] = useState(false)

  const load = async () => setRows(await reportApi.list())

  useEffect(() => {
    load()
  }, [])

  const submit = async () => {
    const values = await form.validateFields()
    await reportApi.create({
      cycle_name: values.cycle_name,
      start_date: values.range[0].format('YYYY-MM-DD'),
      end_date: values.range[1].format('YYYY-MM-DD'),
    })
    showSuccess('周期统计已生成')
    setOpen(false)
    load()
  }

  return (
    <div className="page-stack">
      <Card className="content-card">
        <div className="page-toolbar">
          <div>
            <Typography.Title level={3}>周期统计</Typography.Title>
            <Typography.Text type="secondary">按周期沉淀任务完成率、延期数量和平均绩效分，支持管理复盘。</Typography.Text>
          </div>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              form.resetFields()
              form.setFieldsValue({ range: [dayjs().subtract(6, 'day'), dayjs()] })
              setOpen(true)
            }}
          >
            生成统计
          </Button>
        </div>
        <Table
          rowKey="id"
          dataSource={rows}
          scroll={{ x: 980 }}
          columns={[
            { title: '周期名称', dataIndex: 'cycle_name', width: 180 },
            { title: '开始日期', dataIndex: 'start_date', width: 130 },
            { title: '结束日期', dataIndex: 'end_date', width: 130 },
            { title: '任务总数', dataIndex: 'total_tasks', width: 110 },
            { title: '完成任务', dataIndex: 'completed_tasks', width: 110 },
            { title: '延期任务', dataIndex: 'overdue_tasks', width: 110, render: (v) => <Tag color={v > 0 ? 'warning' : 'success'}>{v}</Tag> },
            { title: '平均绩效分', dataIndex: 'avg_score', width: 130 },
            { title: '生成时间', dataIndex: 'created_at', width: 170, render: (v) => dayjs(v).format('YYYY-MM-DD HH:mm') },
          ]}
          pagination={{ showTotal: (total) => `共 ${total} 条`, showSizeChanger: true }}
        />
      </Card>
      <Modal title="生成周期统计" open={open} onOk={submit} onCancel={() => setOpen(false)} destroyOnClose>
        <Form form={form} layout="vertical" requiredMark>
          <Form.Item label="周期名称" name="cycle_name" rules={[{ required: true, message: '请输入周期名称' }]}>
            <Input placeholder="例如：第 20 周绩效复盘" />
          </Form.Item>
          <Form.Item label="统计周期" name="range" rules={[{ required: true, message: '请选择统计周期' }]}>
            <DatePicker.RangePicker className="full-control" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
