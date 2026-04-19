/**
 * 图像相关 API
 */
import request from '@/utils/request'

export function uploadImage(file, fieldId) {
  const formData = new FormData()
  formData.append('file', file)
  if (fieldId) {
    formData.append('field_id', fieldId)
  }
  return request.post('/images/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    params: fieldId ? { field_id: fieldId } : {},
  })
}

export function getImages(params) {
  return request.get('/images', { params })
}

export function deleteImage(imageId) {
  return request.delete(`/images/${imageId}`)
}
