import { AuditOutlined, CheckCircleOutlined, ClockCircleOutlined, DashboardOutlined, TrophyOutlined } from '@ant-design/icons'
import { Card, Col, Progress, Row, Statistic, Table, Tag, Typography } from 'antd'
import { useEffect, useState } from 'react'
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts'
import { dashboardApi, taskApi, type Task } from '@/api/services'
import { statusColors, statusNames } from '@/lib/dicts'

const metricIcons = [<CheckCircleOutlined />, <AuditOutlined />, <TrophyOutlined />, <ClockCircleOutlined />, <DashboardOutlined />]
const pieColors = ['#8b95a5', '#1677ff', '#f59f00', '#22a06b', '#d92d20', '#c41d7f']

export default function DashboardPage() {
  const [summary, setSummary] = useState<any>(null)
  const [tasks, setTasks] = useState<Task[]>([])

  const load = async () => {
    const [summaryData, taskData] = await Promise.all([dashboardApi.summary(), taskApi.list({ page: 1, page_size: 5 })])
    setSummary(summaryData)
    setTasks(taskData.items)
  }

  useEffect(() => {
    load()
  }, [])

  const metrics = [
    { title: '今日完成任务数', value: summary?.today_completed ?? 0, suffix: '项' },
    { title: '待审核任务数', value: summary?.pending_review ?? 0, suffix: '项' },
    { title: '人均绩效分', value: summary?.avg_score ?? 0, suffix: '分' },
    { title: '延期任务数', value: summary?.overdue_tasks ?? 0, suffix: '项' },
    { title: '项目完成率', value: summary?.completion_rate ?? 0, suffix: '%' },
  ]

  return (
    <div className="page-stack">
      <section className="dashboard-hero">
        <div>
          <Typography.Title level={2}>团队绩效工作台</Typography.Title>
          <Typography.Paragraph>
            聚合任务完成、审核等待、绩效得分和延期风险，帮助主管与审核人员快速定位交付瓶颈。
          </Typography.Paragraph>
        </div>
        <Progress type="circle" percent={summary?.completion_rate ?? 0} size={108} strokeColor="#22a06b" />
      </section>

      <Row gutter={[16, 16]}>
        {metrics.map((item, index) => (
          <Col xs={24} sm={12} lg={8} xl={4.8 as any} key={item.title}>
            <Card className="metric-card">
              <div className="metric-icon">{metricIcons[index]}</div>
              <Statistic title={item.title} value={item.value} suffix={item.suffix} precision={item.title.includes('人均') ? 2 : 0} />
            </Card>
          </Col>
        ))}
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={10}>
          <Card title="任务状态分布" className="content-card">
            <div className="chart-box">
              <ResponsiveContainer width="100%" height={280}>
                <PieChart>
                  <Pie data={summary?.task_status_breakdown || []} dataKey="value" nameKey="name" innerRadius={62} outerRadius={96} paddingAngle={3}>
                    {(summary?.task_status_breakdown || []).map((_: any, index: number) => (
                      <Cell key={index} fill={pieColors[index % pieColors.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </Col>
        <Col xs={24} lg={14}>
          <Card title="绩效分趋势" className="content-card">
            <div className="chart-box">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={summary?.score_trend || []}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="score" fill="#1677ff" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </Col>
      </Row>

      <Card title="近期任务" className="content-card">
        <Table
          rowKey="id"
          dataSource={tasks}
          pagination={false}
          scroll={{ x: 960 }}
          columns={[
            { title: '任务名称', dataIndex: 'title', width: 260, ellipsis: true },
            { title: '执行成员', dataIndex: 'assignee_name', width: 120 },
            {
              title: '状态',
              dataIndex: 'status',
              width: 120,
              render: (value) => <Tag color={statusColors[value]}>{statusNames[value]}</Tag>,
            },
            { title: '截止日期', dataIndex: 'due_date', width: 130 },
            { title: '预计积分', dataIndex: 'estimated_points', width: 110 },
            { title: '已结算积分', dataIndex: 'actual_points', width: 120 },
          ]}
        />
      </Card>
    </div>
  )
}
