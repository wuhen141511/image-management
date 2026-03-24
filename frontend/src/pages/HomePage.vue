<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <FilterBar
        @search="handleSearch"
        @filter-change="handleFilterChange"
      />
      <ImageGrid
        :images="images"
        :loading="loading"
        @load-more="loadMore"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import FilterBar from '../components/FilterBar.vue'
import ImageGrid from '../components/ImageGrid.vue'
import api from '../api/client'

const images = ref<any[]>([])
const loading = ref(false)
const searchParams = ref({
  search: '',
  image_type: '',
  tag_id: '',
  skip: 0,
  limit: 50
})

async function fetchImages() {
  loading.value = true
  try {
    const response = await api.get('/images', { params: searchParams.value })
    if (searchParams.value.skip === 0) {
      images.value = response.data.items
    } else {
      images.value = [...images.value, ...response.data.items]
    }
  } catch (e) {
    console.error('Failed to fetch images:', e)
  } finally {
    loading.value = false
  }
}

function handleSearch(search: string) {
  searchParams.value.search = search
  searchParams.value.skip = 0
  fetchImages()
}

function handleFilterChange(params: any) {
  searchParams.value = { ...searchParams.value, ...params, skip: 0 }
  fetchImages()
}

function loadMore() {
  searchParams.value.skip += searchParams.value.limit
  fetchImages()
}

onMounted(() => {
  fetchImages()
})
</script>
