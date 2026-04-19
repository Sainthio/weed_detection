/**
 * 统计 & 报告 API
 */
import request from '@/utils/request'

export function getOverview() {
  return request.get('/stats/overview')
}

export function getTrend(days = 7) {
  return request.get('/stats/trend', { params: { days } })
}

export function getWeedDistribution() {
  return request.get('/stats/weed_distribution')
}

export function downloadDetectionReport(imageId) {
  return request.get(`/reports/detection/${imageId}`, { responseType: 'blob' })
}

export function downloadFieldReport(fieldId) {
  return request.get(`/reports/field/${fieldId}`, { responseType: 'blob' })
}
