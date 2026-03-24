<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <div class="bg-white rounded-lg shadow p-6">
        <div class="flex justify-between items-center mb-6">
          <h1 class="text-2xl font-bold">标签管理</h1>
          <button
            @click="showAddDialog = true"
            class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600"
          >
            添加标签
          </button>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="border-b">
                <th class="text-left py-3 px-4">名称</th>
                <th class="text-left py-3 px-4">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="tag in tags" :key="tag.id" class="border-b">
                <td class="py-3 px-4">{{ tag.name }}</td>
                <td class="py-3 px-4">
                  <button @click="editTag(tag)" class="text-blue-500 hover:underline mr-3">编辑</button>
                  <button @click="deleteTag(tag.id)" class="text-red-500 hover:underline">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="showAddDialog" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
        <div class="bg-white rounded-lg p-6 w-96">
          <h2 class="text-xl font-bold mb-4">{{ editingTag ? '编辑标签' : '添加标签' }}</h2>
          <input
            v-model="tagName"
            type="text"
            placeholder="标签名称"
            class="w-full px-3 py-2 border rounded-lg mb-4"
          />
          <div class="flex justify-end gap-3">
            <button @click="closeDialog" class="px-4 py-2 border rounded-lg">取消</button>
            <button @click="saveTag" class="px-4 py-2 bg-blue-500 text-white rounded-lg">{{ editingTag ? '保存' : '添加' }}</button>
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

const tags = ref<any[]>([])
const showAddDialog = ref(false)
const tagName = ref('')
const editingTag = ref<any>(null)

async function fetchTags() {
  const response = await api.get('/tags')
  tags.value = response.data
}

function editTag(tag: any) {
  editingTag.value = tag
  tagName.value = tag.name
  showAddDialog.value = true
}

function closeDialog() {
  showAddDialog.value = false
  tagName.value = ''
  editingTag.value = null
}

async function saveTag() {
  try {
    if (editingTag.value) {
      await api.put(`/tags/${editingTag.value.id}`, { name: tagName.value })
    } else {
      await api.post('/tags', { name: tagName.value })
    }
    closeDialog()
    fetchTags()
  } catch (e) {
    console.error('Failed to save tag:', e)
  }
}

async function deleteTag(id: string) {
  if (confirm('确定要删除这个标签吗？')) {
    await api.delete(`/tags/${id}`)
    fetchTags()
  }
}

onMounted(() => {
  fetchTags()
})
</script>
