<template>
  <div>
    <button
      @click="showUpload = true"
      class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600"
    >
      上传图片
    </button>

    <div v-if="showUpload" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg p-6 w-[500px]">
        <h2 class="text-xl font-bold mb-4">上传图片</h2>
        <form @submit.prevent="handleUpload">
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">选择图片</label>
            <input
              type="file"
              accept="image/*"
              @change="handleFileChange"
              class="w-full border rounded-lg p-2"
              required
            />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">二维码内容</label>
            <input
              v-model="form.qr_content"
              type="text"
              class="w-full px-3 py-2 border rounded-lg"
              required
            />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">图片类型</label>
            <select v-model="form.image_type" class="w-full px-3 py-2 border rounded-lg" required>
              <option value="registration">注册图</option>
              <option value="verification">核验图</option>
            </select>
          </div>
          <div v-if="form.image_type === 'verification'" class="mb-4">
            <label class="block text-gray-700 mb-2">关联注册图</label>
            <select v-model="form.registration_image_id" class="w-full px-3 py-2 border rounded-lg">
              <option value="">自动匹配</option>
              <option v-for="img in registrationImages" :key="img.id" :value="img.id">
                {{ img.qr_content }}
              </option>
            </select>
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">标签</label>
            <select v-model="form.tag_ids" multiple class="w-full px-3 py-2 border rounded-lg h-24">
              <option v-for="tag in allTags" :key="tag.id" :value="tag.id">{{ tag.name }}</option>
            </select>
          </div>
          <div class="flex justify-end gap-3">
            <button type="button" @click="showUpload = false" class="px-4 py-2 border rounded-lg">取消</button>
            <button type="submit" :disabled="uploading" class="px-4 py-2 bg-blue-500 text-white rounded-lg disabled:opacity-50">
              {{ uploading ? '上传中...' : '上传' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api/client'

const router = useRouter()
const showUpload = ref(false)
const uploading = ref(false)
const allTags = ref<any[]>([])
const registrationImages = ref<any[]>([])
const form = ref({
  file: null as File | null,
  qr_content: '',
  image_type: 'registration',
  registration_image_id: '',
  tag_ids: [] as string[]
})

async function fetchTags() {
  const response = await api.get('/tags')
  allTags.value = response.data
}

async function fetchRegistrationImages() {
  const response = await api.get('/images', { params: { image_type: 'registration', limit: 100 } })
  registrationImages.value = response.data.items
}

function handleFileChange(e: Event) {
  const target = e.target as HTMLInputElement
  if (target.files && target.files[0]) {
    form.value.file = target.files[0]
  }
}

async function handleUpload() {
  if (!form.value.file) return
  uploading.value = true

  const formData = new FormData()
  formData.append('file', form.value.file)
  formData.append('qr_content', form.value.qr_content)
  formData.append('image_type', form.value.image_type)
  if (form.value.tag_ids.length > 0) {
    formData.append('tag_ids', form.value.tag_ids.join(','))
  }
  if (form.value.registration_image_id) {
    formData.append('registration_image_id', form.value.registration_image_id)
  }

  try {
    await api.post('/images', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    showUpload.value = false
    router.go(0)
  } catch (e: any) {
    alert(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

onMounted(() => {
  fetchTags()
  fetchRegistrationImages()
})
</script>
