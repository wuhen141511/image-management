<template>
  <div class="flex flex-wrap gap-2">
    <span
      v-for="tag in tags"
      :key="tag.id"
      class="inline-flex items-center gap-1 bg-gray-100 px-2 py-1 rounded text-sm"
    >
      {{ tag.name }}
      <button @click="removeTag(tag.id)" class="text-gray-500 hover:text-red-500">&times;</button>
    </span>
    <select
      v-model="selectedTagId"
      @change="addTag"
      class="text-sm border rounded px-2 py-1"
    >
      <option value="">+ 添加标签</option>
      <option v-for="tag in availableTags" :key="tag.id" :value="tag.id">{{ tag.name }}</option>
    </select>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '../api/client'

const props = defineProps<{
  tags: { id: string; name: string }[]
}>()

const emit = defineEmits<{
  update: [string[]]
}>()

const allTags = ref<any[]>([])
const selectedTagId = ref('')

const availableTags = computed(() => {
  const currentIds = props.tags.map(t => t.id)
  return allTags.value.filter(t => !currentIds.includes(t.id))
})

function addTag() {
  if (selectedTagId.value) {
    const tag = allTags.value.find(t => t.id === selectedTagId.value)
    if (tag) {
      emit('update', [...props.tags.map(t => t.id), tag.id])
    }
    selectedTagId.value = ''
  }
}

function removeTag(tagId: string) {
  emit('update', props.tags.filter(t => t.id !== tagId).map(t => t.id))
}

onMounted(async () => {
  const response = await api.get('/tags')
  allTags.value = response.data
})
</script>
