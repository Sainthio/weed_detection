/**
 * 杂草知识库 API
 */
import request from '@/utils/request'

export function getWeedSpecies() {
  return request.get('/weed-species')
}

export function getWeedSpeciesById(id) {
  return request.get(`/weed-species/${id}`)
}

export function createWeedSpecies(data) {
  return request.post('/weed-species', data)
}

export function updateWeedSpecies(id, data) {
  return request.put(`/weed-species/${id}`, data)
}
