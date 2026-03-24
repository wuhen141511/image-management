<template>
  <div>
    <div v-if="loading && images.length === 0" class="flex justify-center py-20">
      <div class="text-gray-500">加载中...</div>
    </div>
    <div v-else-if="images.length === 0" class="flex justify-center py-20">
      <div class="text-gray-500">暂无图片</div>
    </div>
    <div v-else>
      <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
        <ImageCard v-for="image in images" :key="image.id" :image="image" />
      </div>
      <div v-if="loading" class="flex justify-center py-4">
        <div class="text-gray-400">加载更多...</div>
      </div>
      <div v-else class="flex justify-center py-4">
        <button
          @click="$emit('load-more')"
          class="px-4 py-2 border rounded-lg hover:bg-gray-50"
        >
          加载更多
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import ImageCard from './ImageCard.vue'

defineProps<{
  images: any[]
  loading: boolean
}>()

defineEmits<{
  'load-more': []
}>()
</script>
