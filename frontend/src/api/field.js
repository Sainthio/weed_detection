/**
 * 田间地块 API
 */
import request from '@/utils/request'

export function getFields() {
  return request.get('/fields')
}

export function createField(data) {
  return request.post('/fields', data)
}

export function updateField(fieldId, data) {
  return request.put(`/fields/${fieldId}`, data)
}

export function deleteField(fieldId) {
  return request.delete(`/fields/${fieldId}`)
}

export function getFieldStats(fieldId) {
  return request.get(`/stats/field/${fieldId}`)
}
