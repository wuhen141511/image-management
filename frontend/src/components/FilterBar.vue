<template>
  <div class="bg-white rounded-lg shadow p-4 mb-6">
    <div class="flex flex-wrap gap-4">
      <div class="flex-1 min-w-[200px]">
        <input
          v-model="searchText"
          type="text"
          placeholder="搜索二维码内容..."
          class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          @keyup.enter="emit('search', searchText)"
        />
      </div>
      <select
        v-model="selectedType"
        class="px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        @change="emit('filter-change', { image_type: selectedType })"
      >
        <option value="">全部类型</option>
        <option value="registration">注册图</option>
        <option value="verification">核验图</option>
      </select>
      <select
        v-model="selectedTag"
        class="px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        @change="emit('filter-change', { tag_id: selectedTag })"
      >
        <option value="">全部标签</option>
        <option v-for="tag in tags" :key="tag.id" :value="tag.id">{{ tag.name }}</option>
      </select>
      <button
        @click="handleSearch"
        class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
      >
        搜索
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api/client'

const searchText = ref('')
const selectedType = ref('')
const selectedTag = ref('')
const tags = ref<any[]>([])

const emit = defineEmits<{
  'search': [string]
  'filter-change': [any]
}>()

async function fetchTags() {
  const response = await api.get('/tags')
  tags.value = response.data
}

function handleSearch() {
  emit('search', searchText.value)
}

onMounted(() => {
  fetchTags()
})
</script>
