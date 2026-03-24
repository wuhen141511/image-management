<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <div class="bg-white rounded-lg shadow p-6">
        <div class="flex justify-between items-center mb-6">
          <h1 class="text-2xl font-bold">用户管理</h1>
          <button
            @click="showAddDialog = true"
            class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600"
          >
            添加用户
          </button>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="border-b">
                <th class="text-left py-3 px-4">用户名</th>
                <th class="text-left py-3 px-4">角色</th>
                <th class="text-left py-3 px-4">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id" class="border-b">
                <td class="py-3 px-4">{{ user.username }}</td>
                <td class="py-3 px-4">{{ roleNames[user.role] || user.role }}</td>
                <td class="py-3 px-4">
                  <button @click="editUser(user)" class="text-blue-500 hover:underline mr-3">编辑</button>
                  <button @click="deleteUser(user.id)" class="text-red-500 hover:underline">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="showAddDialog" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
        <div class="bg-white rounded-lg p-6 w-96">
          <h2 class="text-xl font-bold mb-4">{{ editingUser ? '编辑用户' : '添加用户' }}</h2>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">用户名</label>
            <input v-model="form.username" type="text" class="w-full px-3 py-2 border rounded-lg" />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">密码</label>
            <input v-model="form.password" type="password" class="w-full px-3 py-2 border rounded-lg" />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">角色</label>
            <select v-model="form.role" class="w-full px-3 py-2 border rounded-lg">
              <option value="admin">管理员</option>
              <option value="editor">编辑</option>
              <option value="uploader">上传者</option>
              <option value="viewer">查看者</option>
            </select>
          </div>
          <div class="flex justify-end gap-3">
            <button @click="closeDialog" class="px-4 py-2 border rounded-lg">取消</button>
            <button @click="saveUser" class="px-4 py-2 bg-blue-500 text-white rounded-lg">{{ editingUser ? '保存' : '添加' }}</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import api from '../api/client'

const users = ref<any[]>([])
const showAddDialog = ref(false)
const editingUser = ref<any>(null)
const form = ref({ username: '', password: '', role: 'viewer' })
const roleNames: Record<string, string> = {
  admin: '管理员',
  editor: '编辑',
  uploader: '上传者',
  viewer: '查看者'
}

async function fetchUsers() {
  const response = await api.get('/users')
  users.value = response.data
}

function editUser(user: any) {
  editingUser.value = user
  form.value = { username: user.username, password: '', role: user.role }
  showAddDialog.value = true
}

function closeDialog() {
  showAddDialog.value = false
  form.value = { username: '', password: '', role: 'viewer' }
  editingUser.value = null
}

async function saveUser() {
  try {
    if (editingUser.value) {
      await api.put(`/users/${editingUser.value.id}`, form.value)
    } else {
      await api.post('/users', form.value)
    }
    closeDialog()
    fetchUsers()
  } catch (e) {
    console.error('Failed to save user:', e)
  }
}

async function deleteUser(id: string) {
  if (confirm('确定要删除这个用户吗？')) {
    await api.delete(`/users/${id}`)
    fetchUsers()
  }
}

onMounted(() => {
  fetchUsers()
})
</script>
