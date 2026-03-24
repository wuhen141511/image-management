<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <div v-if="loading" class="flex justify-center py-20">
        <div class="text-gray-500">加载中...</div>
      </div>
      <div v-else-if="image" class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="lg:col-span-2">
          <img
            :src="`/api/${image.file_path}`"
            :alt="image.qr_content"
            class="w-full rounded-lg shadow-lg"
          />
        </div>
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-xl font-bold mb-4">图片信息</h2>
          <div class="space-y-3">
            <div><span class="font-semibold">二维码内容:</span> {{ image.qr_content }}</div>
            <div><span class="font-semibold">类型:</span> {{ image.image_type === 'registration' ? '注册图' : '核验图' }}</div>
            <div><span class="font-semibold">上传时间:</span> {{ new Date(image.created_at).toLocaleString() }}</div>

            <div class="border-t pt-3 mt-3">
              <h3 class="font-semibold mb-2">标签</h3>
              <TagInput
                :tags="image.tags"
                @update="updateTags"
              />
            </div>

            <div class="border-t pt-3 mt-3">
              <h3 class="font-semibold mb-2">属性</h3>
              <AttributeEditor
                :attributes="image.attributes"
                @update="updateAttributes"
              />
            </div>

            <div v-if="relatedImages.length > 0" class="border-t pt-3 mt-3">
              <h3 class="font-semibold mb-2">关联图片</h3>
              <div class="grid grid-cols-3 gap-2">
                <router-link
                  v-for="rel in relatedImages"
                  :key="rel.id"
                  :to="`/images/${rel.id}`"
                >
                  <img :src="`/api/${rel.thumbnail_path}`" class="w-full rounded" />
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import NavBar from '../components/NavBar.vue'
import TagInput from '../components/TagInput.vue'
import AttributeEditor from '../components/AttributeEditor.vue'
import api from '../api/client'

const route = useRoute()
const image = ref<any>(null)
const relatedImages = ref<any[]>([])
const loading = ref(true)

async function fetchImage() {
  loading.value = true
  try {
    const response = await api.get(`/images/${route.params.id}`)
    image.value = response.data

    const relatedResponse = await api.get(`/images/${route.params.id}/related`)
    relatedImages.value = relatedResponse.data
  } catch (e) {
    console.error('Failed to fetch image:', e)
  } finally {
    loading.value = false
  }
}

async function updateTags(tagIds: string[]) {
  try {
    await api.put(`/images/${route.params.id}`, { tag_ids: tagIds })
    await fetchImage()
  } catch (e) {
    console.error('Failed to update tags:', e)
  }
}

async function updateAttributes(attributes: Record<string, string>) {
  try {
    await api.put(`/images/${route.params.id}`, { attributes })
    await fetchImage()
  } catch (e) {
    console.error('Failed to update attributes:', e)
  }
}

onMounted(() => {
  fetchImage()
})
</script>
