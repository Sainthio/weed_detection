/**
 * 认证相关 API
 */
import request from '@/utils/request'

export function loginApi(data) {
  return request.post('/auth/login', data)
}

export function registerApi(data) {
  return request.post('/auth/register', data)
}

export function getUserInfo() {
  return request.get('/users/me')
}

export function updateUser(userId, data) {
  return request.put(`/users/${userId}`, data)
}
