# 绩效驱动任务协作平台

**Slogan：让团队任务交付、审核流转与绩效积分结算形成可追踪闭环。**

## 🧭 项目摘要

本项目面向团队任务协作、绩效积分和目标达成管理场景，解决“任务执行过程不可追踪、审核反馈分散、绩效评分缺少依据”的管理痛点。平台通过任务创建、目标分解、成员执行、审核通过/驳回、规则化计分和周期统计，把团队协作过程沉淀为可复盘、可量化、可持续优化的数据资产。

## 🛠 技术栈

- Frontend: React 18 + Vite + Ant Design + Recharts + Zustand
- Backend: Python FastAPI + Pydantic + SQLAlchemy 2.x
- Database: SQLite 本地落盘
- Infra: 单 Dockerfile 构建

## 🚀 启动指南 (How to Run)

1. 确保 Docker Desktop 已启动。
2. 在 `environment/` 目录执行：`docker build -t item20:latest .`
3. 再执行：`docker run --rm -p 8000:8000 item20:latest`
4. 打开 `http://localhost:8000` 使用系统。

## 🔗 服务地址 (Services)

- App: http://localhost:8000
- Backend Swagger: http://localhost:8000/docs
- Backend Health: http://localhost:8000/health

## 🧪 测试账号

- Admin: admin / 123456
- 团队主管: leader / 123456
- 审核人员: reviewer / 123456
- 执行成员: member / 123456

首次启动时，后端会自动校验并修正 `admin` 账号：若不存在则创建，若密码、角色或状态不符合要求则修正为可用管理员。

## 🏗️ 系统架构

```mermaid
flowchart LR
    U[团队用户] --> FE[React + Ant Design 前端]
    FE --> API[FastAPI REST API]
    API --> Auth[JWT 鉴权与角色权限]
    API --> Task[任务/目标/评论/审核服务]
    API --> Score[绩效规则与评分服务]
    API --> Report[周期统计服务]
    Auth --> DB[(SQLite)]
    Task --> DB
    Score --> DB
    Report --> DB
```

核心模块职责：

- 任务管理：主管创建任务、分配成员、设置审核人员、维护状态和延期原因。
- 目标分解：把任务拆成目标项，记录权重、进度和负责人。
- 审核流转：成员提交任务后由审核人员通过或驳回，并写入审核日志。
- 绩效规则：配置基础分、延期扣分、驳回扣分和提前完成奖励。
- 周期统计：汇总完成率、延期数、平均绩效分和任务分布。

## 💾 数据设计

```mermaid
erDiagram
    users ||--o{ tasks : creates
    users ||--o{ tasks : assigned
    users ||--o{ comments : writes
    users ||--o{ score_records : earns
    project_boards ||--o{ tasks : contains
    tasks ||--o{ target_items : decomposes
    tasks ||--o{ comments : discusses
    tasks ||--o{ review_logs : records
    tasks ||--o{ score_records : settles
    performance_rules ||--o{ score_records : calculates
    cycle_reports }o--|| users : created_by

    users {
      int id PK
      varchar username
      varchar role
      varchar status
    }
    tasks {
      int id PK
      varchar title
      varchar status
      int assignee_id FK
      int reviewer_id FK
      date due_date
    }
    performance_rules {
      int id PK
      double base_score
      double delay_penalty
      double rejection_penalty
    }
    score_records {
      int id PK
      int task_id FK
      int user_id FK
      double score_value
    }
```

数据库配置要点：

- Type: SQLite
- Path: `/app/data/performance_platform.db`
- Charset: `utf8mb4`
- Database: `performance_platform`

## 📷 功能介绍

- 登录与角色权限：系统管理员、团队主管、执行成员、审核人员进入后看到符合角色的功能入口。
- 工作台指标：今日完成任务数、待审核任务数、人均绩效分、延期任务数、项目完成率。
- 任务闭环：创建任务、目标拆解、提交审核、审核通过/驳回、延期记录、协作评论。
- 绩效结算：审核通过自动按规则计算绩效分，驳回和延期会记录原因并影响评分。
- 周期统计：按时间范围生成周期报告，支持团队复盘。

## 🔌 接口说明

所有业务接口统一返回：

```json
{
  "code": 200,
  "message": "成功",
  "data": {}
}
```

主要接口：

- `POST /api/auth/login`：登录并返回 JWT。
- `GET /api/auth/me`：获取当前用户信息。
- `GET /api/dashboard/summary`：获取工作台统计指标。
- `GET /api/tasks`：分页查询任务列表。
- `POST /api/tasks`：创建任务并可同步创建目标项。
- `POST /api/tasks/{id}/submit`：提交任务审核。
- `POST /api/tasks/{id}/review`：审核通过或驳回。
- `GET /api/rules`：查询绩效规则。
- `GET /api/scores`：查询评分记录。
- `GET /api/reports`：查询周期统计。

更多接口可访问 Swagger： http://localhost:8000/docs

## 🧩 核心实现路径

1. 数据结构建模：围绕任务、目标、规则、评分、评论、审核日志和周期报告建立 SQLite 表与 SQLAlchemy 模型。
2. 业务闭环实现：任务创建后可拆分目标，成员提交审核，审核动作触发绩效分自动计算。
3. 前后端真实联动：React 页面通过 Axios 调用 FastAPI，所有数据读写都进入同一个容器中的数据库。
4. 角色化后台体验：根据角色显示不同菜单与操作入口，避免普通成员访问管理入口。
5. 容器化交付：单 Dockerfile 构建，启动后直接访问统一端口。

## 📁 项目结构

```text
Project_Root/
├── README.md                 # 项目交付说明
├── init.sql                   # 初始表结构与基础数据参考
├── backend/
│   ├── requirements.txt       # Python 依赖
│   └── app/
│       ├── api/routers/       # REST API 路由
│       ├── core/              # 配置、日志、安全与依赖
│       ├── models/            # SQLAlchemy ORM 模型
│       ├── schemas/           # Pydantic DTO
│       └── services/          # 业务服务层
└── frontend/
    ├── package-lock.json      # npm ci 锁文件
    └── src/
        ├── api/               # Axios 请求封装
        ├── layouts/           # 后台应用壳
        ├── pages/             # 登录、工作台、任务、审核、绩效、看板、统计
        ├── store/             # 登录态管理
        └── styles/            # 全局视觉样式
```

## 🔧 Professional Engineering Practices

### 1. 日志系统

后端使用 Python `logging` 输出结构化运行日志，可通过容器日志查看启动和异常信息。

### 2. 错误处理

后端统一返回 `{code, message, data}`；前端 Axios 拦截器按“后端业务消息优先”展示单一 Toast，并对 2 秒内重复消息去重。

### 3. 数据校验

后端使用 Pydantic 校验登录、任务、目标、规则、评论和周期统计参数；前端 Ant Design Form 提供中文必填、邮箱、手机号和密码长度提示。

### 4. 接口设计

接口围绕资源拆分为认证、用户、任务、目标、评论、审核、规则、评分、看板和周期统计，业务动作使用清晰路径表达，如 `/tasks/{id}/review`。

### 5. 生产级特性清单

| 维度 | 状态 |
| --- | --- |
| 单 Dockerfile 一键启动 | ✅ |
| 前后端统一端口访问 | ✅ |
| SQLite 本地持久化 | ✅ |
| utf8mb4 中文编码 | ✅ |
| JWT 鉴权 | ✅ |
| 角色化菜单与权限 | ✅ |
| 统一响应体 | ✅ |
| 统一错误提示与去重 | ✅ |
| SQLAlchemy ORM | ✅ |
| 初始化演示数据 | ✅ |
| 响应式后台界面 | ✅ |

## 🐳 Docker 镜像配置

常用镜像：

| 技术栈 | 镜像 |
| --- | --- |
| Node.js | `node:20-bookworm-slim` |
| Python | `python:3.11-slim-bookworm` |

端口冲突时，改宿主机映射端口即可，容器内服务端口保持 `8000` 不变。
