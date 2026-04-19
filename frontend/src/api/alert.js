/**
 * 预警相关 API
 */
import request from '@/utils/request'

export function getAlerts(params) {
  return request.get('/alerts', { params })
}

export function markAlertRead(alertId) {
  return request.put(`/alerts/${alertId}/read`)
}

export function getAlertSettings() {
  return request.get('/alerts/settings')
}

export function saveAlertSetting(data) {
  return request.post('/alerts/settings', data)
}

export function getUnreadCount() {
  return request.get('/alerts/unread-count')
}
