<template>
  <router-link :to="`/images/${image.id}`" class="block">
    <div class="bg-white rounded-lg shadow hover:shadow-lg transition-shadow overflow-hidden">
      <div class="aspect-square bg-gray-100">
        <img
          :src="thumbnailUrl"
          :alt="image.qr_content"
          class="w-full h-full object-cover"
        />
      </div>
      <div class="p-3">
        <div class="flex items-center gap-2 mb-2">
          <span
            :class="[
              'text-xs px-2 py-1 rounded',
              image.image_type === 'registration' ? 'bg-green-100 text-green-700' : 'bg-blue-100 text-blue-700'
            ]"
          >
            {{ image.image_type === 'registration' ? '注册图' : '核验图' }}
          </span>
        </div>
        <p class="text-sm text-gray-600 truncate">{{ image.qr_content }}</p>
        <div class="flex flex-wrap gap-1 mt-2">
          <span
            v-for="tag in image.tags?.slice(0, 3)"
            :key="tag.id"
            class="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded"
          >
            {{ tag.name }}
          </span>
          <span v-if="image.tags?.length > 3" class="text-xs text-gray-400">
            +{{ image.tags.length - 3 }}
          </span>
        </div>
      </div>
    </div>
  </router-link>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  image: {
    id: string
    qr_content: string
    image_type: string
    thumbnail_path?: string
    tags?: any[]
  }
}>()

const thumbnailUrl = computed(() => {
  return props.image.thumbnail_path ? `/api/${props.image.thumbnail_path}` : '/placeholder.png'
})
</script>
