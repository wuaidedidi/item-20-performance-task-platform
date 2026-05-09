import { CommentOutlined, EditOutlined, PlusOutlined, SendOutlined, WarningOutlined } from '@ant-design/icons'
import {
  Button,
  Card,
  DatePicker,
  Drawer,
  Form,
  Input,
  InputNumber,
  Modal,
  Popconfirm,
  Select,
  Space,
  Table,
  Tabs,
  Tag,
  Typography,
} from 'antd'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { useEffect, useState } from 'react'
import { boardApi, taskApi, userApi, type Task, type User } from '@/api/services'
import { showSuccess } from '@/api/http'
import { priorityNames, statusColors, statusNames } from '@/lib/dicts'
import { useAuthStore } from '@/store/authStore'

const priorityOptions = [
  { label: '低', value: 'low' },
  { label: '中', value: 'medium' },
  { label: '高', value: 'high' },
  { label: '紧急', value: 'urgent' },
]

export default function TasksPage() {
  const { user } = useAuthStore()
  const [form] = Form.useForm()
  const [commentForm] = Form.useForm()
  const [delayForm] = Form.useForm()
  const [tasks, setTasks] = useState<Task[]>([])
  const [users, setUsers] = useState<User[]>([])
  const [boards, setBoards] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [open, setOpen] = useState(false)
  const [detailOpen, setDetailOpen] = useState(false)
  const [delayOpen, setDelayOpen] = useState(false)
  const [current, setCurrent] = useState<Task | null>(null)
  const [targets, setTargets] = useState<any[]>([])
  const [comments, setComments] = useState<any[]>([])
  const [reviews, setReviews] = useState<any[]>([])
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 })
  const [filters, setFilters] = useState({ keyword: '', status: undefined as string | undefined })

  const canManage = user?.role === 'admin' || user?.role === 'leader'

  const loadOptions = async () => {
    const [userRows, boardRows] = await Promise.all([userApi.select(), boardApi.list()])
    setUsers(userRows)
    setBoards(boardRows)
  }

  const loadTasks = async (page = pagination.current, pageSize = pagination.pageSize) => {
    setLoading(true)
    try {
      const data = await taskApi.list({ page, page_size: pageSize, keyword: filters.keyword || undefined, status: filters.status })
      setTasks(data.items)
      setPagination({ current: data.page, pageSize: data.pageSize, total: data.total })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadOptions()
  }, [])

  useEffect(() => {
    loadTasks(1, pagination.pageSize)
  }, [filters.status])

  const openCreate = () => {
    setCurrent(null)
    form.resetFields()
    form.setFieldsValue({ priority: 'medium', estimated_points: 10, target_items: [{ target_name: '', target_weight: 100, progress_percent: 0 }] })
    setOpen(true)
  }

  const openEdit = (record: Task) => {
    setCurrent(record)
    form.setFieldsValue({
      ...record,
      due_date: record.due_date ? dayjs(record.due_date) : undefined,
      target_items: [],
    })
    setOpen(true)
  }

  const submitTaskForm = async () => {
    const values = await form.validateFields()
    const payload = {
      ...values,
      due_date: values.due_date ? values.due_date.format('YYYY-MM-DD') : null,
      target_items: values.target_items || [],
    }
    if (current) {
      await taskApi.update(current.id, payload)
      showSuccess('任务已更新')
    } else {
      await taskApi.create(payload)
      showSuccess('任务已创建')
    }
    setOpen(false)
    loadTasks()
  }

  const openDetail = async (record: Task) => {
    setCurrent(record)
    const [targetRows, commentRows, reviewRows] = await Promise.all([taskApi.targets(record.id), taskApi.comments(record.id), taskApi.reviews(record.id)])
    setTargets(targetRows)
    setComments(commentRows)
    setReviews(reviewRows)
    setDetailOpen(true)
  }

  const submitForReview = async (record: Task) => {
    await taskApi.submit(record.id, '已完成执行，提交审核。')
    showSuccess('任务已提交审核')
    loadTasks()
  }

  const submitDelay = async () => {
    const values = await delayForm.validateFields()
    if (!current) return
    await taskApi.delay(current.id, values.reason)
    showSuccess('延期原因已记录')
    setDelayOpen(false)
    loadTasks()
  }

  const addComment = async () => {
    const values = await commentForm.validateFields()
    if (!current) return
    await taskApi.addComment(current.id, values.content)
    showSuccess('评论已发布')
    commentForm.resetFields()
    const commentRows = await taskApi.comments(current.id)
    setComments(commentRows)
  }

  const columns: ColumnsType<Task> = [
    { title: '任务名称', dataIndex: 'title', width: 260, ellipsis: true, fixed: 'left' },
    { title: '执行成员', dataIndex: 'assignee_name', width: 120 },
    { title: '审核人员', dataIndex: 'reviewer_name', width: 120 },
    { title: '优先级', dataIndex: 'priority', width: 90, render: (v) => priorityNames[v] },
    { title: '状态', dataIndex: 'status', width: 120, render: (v) => <Tag color={statusColors[v]}>{statusNames[v]}</Tag> },
    { title: '目标数', dataIndex: 'target_count', width: 90 },
    { title: '评论数', dataIndex: 'comment_count', width: 90 },
    { title: '截止日期', dataIndex: 'due_date', width: 130 },
    { title: '绩效分', dataIndex: 'score_total', width: 100 },
    {
      title: '操作',
      width: 260,
      fixed: 'right',
      render: (_, record) => (
        <Space>
          <Button size="small" icon={<CommentOutlined />} onClick={() => openDetail(record)}>
            详情
          </Button>
          {canManage && (
            <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)}>
              编辑
            </Button>
          )}
          {['draft', 'in_progress', 'rejected', 'delayed'].includes(record.status) && (
            <Popconfirm title="确认提交审核？" okText="提交" cancelText="取消" onConfirm={() => submitForReview(record)}>
              <Button size="small" type="primary" icon={<SendOutlined />}>
                提交
              </Button>
            </Popconfirm>
          )}
          {canManage && (
            <Button
              size="small"
              danger
              icon={<WarningOutlined />}
              onClick={() => {
                setCurrent(record)
                delayForm.resetFields()
                setDelayOpen(true)
              }}
            >
              延期
            </Button>
          )}
        </Space>
      ),
    },
  ]

  return (
    <div className="page-stack">
      <Card className="content-card">
        <div className="page-toolbar">
          <div>
            <Typography.Title level={3}>任务管理</Typography.Title>
            <Typography.Text type="secondary">创建任务、分解目标、提交审核并跟踪绩效结算。</Typography.Text>
          </div>
          {canManage && (
            <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
              新建任务
            </Button>
          )}
        </div>
        <div className="filter-bar">
          <Input.Search
            placeholder="搜索任务名称"
            allowClear
            value={filters.keyword}
            onChange={(e) => setFilters((old) => ({ ...old, keyword: e.target.value }))}
            onSearch={() => loadTasks(1, pagination.pageSize)}
            className="search-input"
          />
          <Select
            placeholder="任务状态"
            allowClear
            value={filters.status}
            onChange={(status) => setFilters((old) => ({ ...old, status }))}
            options={Object.entries(statusNames).map(([value, label]) => ({ value, label }))}
            className="compact-select"
          />
        </div>
        <Table
          rowKey="id"
          loading={loading}
          columns={columns}
          dataSource={tasks}
          scroll={{ x: 1320 }}
          pagination={{
            current: pagination.current,
            pageSize: pagination.pageSize,
            total: pagination.total,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
            onChange: (page, pageSize) => loadTasks(page, pageSize),
          }}
        />
      </Card>

      <Modal title={current ? '编辑任务' : '新建任务'} open={open} onOk={submitTaskForm} onCancel={() => setOpen(false)} width={820} destroyOnClose>
        <Form form={form} layout="vertical" requiredMark>
          <div className="form-grid">
            <Form.Item label="任务名称" name="title" rules={[{ required: true, message: '请输入任务名称' }]}>
              <Input placeholder="请输入任务名称" />
            </Form.Item>
            <Form.Item label="优先级" name="priority" rules={[{ required: true, message: '请选择优先级' }]}>
              <Select options={priorityOptions} />
            </Form.Item>
            <Form.Item label="执行成员" name="assignee_id" rules={[{ required: true, message: '请选择执行成员' }]}>
              <Select options={users.map((item) => ({ value: item.id, label: `${item.display_name}（${item.username}）` }))} />
            </Form.Item>
            <Form.Item label="审核人员" name="reviewer_id" rules={[{ required: true, message: '请选择审核人员' }]}>
              <Select options={users.filter((item) => item.role === 'reviewer' || item.role === 'leader' || item.role === 'admin').map((item) => ({ value: item.id, label: item.display_name }))} />
            </Form.Item>
            <Form.Item label="所属看板" name="board_id">
              <Select allowClear options={boards.map((item) => ({ value: item.id, label: item.board_name }))} />
            </Form.Item>
            <Form.Item label="截止日期" name="due_date">
              <DatePicker className="full-control" />
            </Form.Item>
            <Form.Item label="预计积分" name="estimated_points">
              <InputNumber min={0} max={999} className="full-control" />
            </Form.Item>
          </div>
          <Form.Item label="任务说明" name="description">
            <Input.TextArea rows={3} placeholder="补充任务背景和交付标准" />
          </Form.Item>
          {!current && (
            <Form.List name="target_items">
              {(fields, { add, remove }) => (
                <div className="target-editor">
                  <div className="target-editor-head">
                    <strong>目标分解</strong>
                    <Button size="small" onClick={() => add({ target_name: '', target_weight: 0, progress_percent: 0 })}>
                      添加目标
                    </Button>
                  </div>
                  {fields.map((field) => (
                    <Space key={field.key} align="baseline" className="target-line">
                      <Form.Item {...field} name={[field.name, 'target_name']} rules={[{ required: true, message: '请输入目标名称' }]}>
                        <Input placeholder="目标名称" />
                      </Form.Item>
                      <Form.Item {...field} name={[field.name, 'target_weight']}>
                        <InputNumber min={0} max={100} addonAfter="%" />
                      </Form.Item>
                      <Form.Item {...field} name={[field.name, 'progress_percent']}>
                        <InputNumber min={0} max={100} addonAfter="%" />
                      </Form.Item>
                      <Button danger onClick={() => remove(field.name)}>
                        删除
                      </Button>
                    </Space>
                  ))}
                </div>
              )}
            </Form.List>
          )}
        </Form>
      </Modal>

      <Modal title="记录延期原因" open={delayOpen} onOk={submitDelay} onCancel={() => setDelayOpen(false)} destroyOnClose>
        <Form form={delayForm} layout="vertical" requiredMark>
          <Form.Item label="延期原因" name="reason" rules={[{ required: true, message: '请输入延期原因' }]}>
            <Input.TextArea rows={4} placeholder="请说明延期原因，系统会记录并影响绩效评分" />
          </Form.Item>
        </Form>
      </Modal>

      <Drawer title={current?.title} open={detailOpen} onClose={() => setDetailOpen(false)} width={720}>
        <Tabs
          items={[
            {
              key: 'targets',
              label: '目标分解',
              children: (
                <Table
                  rowKey="id"
                  dataSource={targets}
                  pagination={false}
                  columns={[
                    { title: '目标名称', dataIndex: 'target_name', ellipsis: true },
                    { title: '权重', dataIndex: 'target_weight', width: 90, render: (v) => `${v}%` },
                    { title: '进度', dataIndex: 'progress_percent', width: 90, render: (v) => `${v}%` },
                  ]}
                />
              ),
            },
            {
              key: 'comments',
              label: '协作评论',
              children: (
                <div className="drawer-stack">
                  <Form form={commentForm} layout="vertical">
                    <Form.Item name="content" rules={[{ required: true, message: '请输入评论内容' }]}>
                      <Input.TextArea rows={3} placeholder="输入协作评论" />
                    </Form.Item>
                    <Button type="primary" onClick={addComment}>
                      发布评论
                    </Button>
                  </Form>
                  <div className="comment-list">
                    {comments.map((item) => (
                      <div className="comment-item" key={item.id}>
                        <strong>{item.user_name}</strong>
                        <span>{dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}</span>
                        <p>{item.content}</p>
                      </div>
                    ))}
                  </div>
                </div>
              ),
            },
            {
              key: 'reviews',
              label: '审核流转',
              children: (
                <div className="timeline-list">
                  {reviews.map((item) => (
                    <div className="timeline-item" key={item.id}>
                      <Tag>{item.action}</Tag>
                      <strong>{item.reviewer_name || '系统'}</strong>
                      <span>{dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}</span>
                      <p>{item.reason || '无补充说明'}</p>
                    </div>
                  ))}
                </div>
              ),
            },
          ]}
        />
      </Drawer>
    </div>
  )
}
