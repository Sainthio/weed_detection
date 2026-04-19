/**
 * 模型管理 API
 */
import request from '@/utils/request'

export function getModels() {
  return request.get('/models')
}

export function uploadModel(formData) {
  return request.post('/models/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function activateModel(modelId) {
  return request.put(`/models/${modelId}/activate`)
}
