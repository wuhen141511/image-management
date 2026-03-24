<template>
  <nav class="bg-white shadow-sm">
    <div class="container mx-auto px-4">
      <div class="flex justify-between items-center h-16">
        <div class="flex items-center gap-6">
          <router-link to="/" class="text-xl font-bold text-blue-600">图片管理</router-link>
          <div class="flex gap-4">
            <router-link to="/" class="text-gray-700 hover:text-blue-600">图片库</router-link>
            <router-link v-if="isAdmin" to="/admin/tags" class="text-gray-700 hover:text-blue-600">标签管理</router-link>
            <router-link v-if="isAdmin" to="/admin/users" class="text-gray-700 hover:text-blue-600">用户管理</router-link>
          </div>
        </div>
        <div class="flex items-center gap-4">
          <UploadButton v-if="canUpload" />
          <span class="text-gray-600">{{ user?.username }}</span>
          <button @click="handleLogout" class="text-gray-500 hover:text-red-600">退出</button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import UploadButton from './UploadButton.vue'

const router = useRouter()
const authStore = useAuthStore()
const user = computed(() => authStore.user)
const isAdmin = computed(() => user.value?.role === 'admin')
const canUpload = computed(() => ['admin', 'editor', 'uploader'].includes(user.value?.role || ''))

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>
