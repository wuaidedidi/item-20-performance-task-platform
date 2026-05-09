export const roleNames: Record<string, string> = {
  admin: '系统管理员',
  leader: '团队主管',
  member: '执行成员',
  reviewer: '审核人员',
}

export const statusNames: Record<string, string> = {
  draft: '待执行',
  in_progress: '进行中',
  pending_review: '待审核',
  approved: '已完成',
  rejected: '已驳回',
  delayed: '已延期',
}

export const statusColors: Record<string, string> = {
  draft: 'default',
  in_progress: 'processing',
  pending_review: 'warning',
  approved: 'success',
  rejected: 'error',
  delayed: 'magenta',
}

export const priorityNames: Record<string, string> = {
  low: '低',
  medium: '中',
  high: '高',
  urgent: '紧急',
}
