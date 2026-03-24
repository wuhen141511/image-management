import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api/client'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const user = ref<{ id: string; username: string; role: string } | null>(
    JSON.parse(localStorage.getItem('user') || 'null')
  )

  const isAuthenticated = computed(() => !!token.value)

  async function login(username: string, password: string) {
    const response = await api.post('/auth/login', { username, password })
    token.value = response.data.access_token

    // Decode token payload (simple base64 decode for user info)
    const payload = JSON.parse(atob(response.data.access_token.split('.')[1]))

    // Fetch user info
    const userResponse = await api.get('/users')
    const currentUser = userResponse.data.find((u: any) => u.id === payload.sub)

    if (currentUser) {
      user.value = { id: currentUser.id, username: currentUser.username, role: currentUser.role }
    }

    localStorage.setItem('token', token.value)
    if (user.value) {
      localStorage.setItem('user', JSON.stringify(user.value))
    }
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return { token, user, isAuthenticated, login, logout }
})