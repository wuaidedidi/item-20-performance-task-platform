import { App } from 'antd'
import { useEffect } from 'react'
import { bindMessageApi } from '@/api/http'

export default function AppMessageBinder() {
  const { message } = App.useApp()
  useEffect(() => {
    bindMessageApi(message)
  }, [message])
  return null
}
