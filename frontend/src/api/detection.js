/**
 * 检测相关 API
 */
import request from '@/utils/request'

export function detectImage(imageId) {
  return request.post(`/detect/${imageId}`)
}

export function getDetections(params) {
  return request.get('/detections', { params })
}

export function getDetectionsByImage(imageId) {
  return request.get(`/detections/${imageId}`)
}
