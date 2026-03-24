<template>
  <div class="space-y-2">
    <div v-for="(value, key) in attributes" :key="key" class="flex items-center gap-2">
      <span class="text-sm text-gray-600 w-20">{{ key }}:</span>
      <input
        :value="value"
        @change="updateAttribute(key as string, ($event.target as HTMLInputElement).value)"
        class="flex-1 text-sm border rounded px-2 py-1"
      />
    </div>
    <div v-if="Object.keys(attributes).length === 0" class="text-gray-400 text-sm">
      暂无属性
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  attributes: Record<string, string>
}>()

const emit = defineEmits<{
  update: [Record<string, string>]
}>()

function updateAttribute(key: string, value: string) {
  emit('update', { [key]: value })
}
</script>
