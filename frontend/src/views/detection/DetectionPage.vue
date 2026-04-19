<template>
  <div class="detection-page">
    <el-page-header @back="$router.back()" title="返回">
      <template #content>
        <span>图像 #{{ imageId }} 检测结果</span>
      </template>
    </el-page-header>

    <el-row :gutter="20" style="margin-top: 20px" v-loading="loading">
      <!-- 左侧：结果图 -->
      <el-col :span="14">
        <el-card shadow="hover">
          <template #header><span>检测结果图</span></template>
          <el-image
            v-if="result.result_url"
            :src="baseUrl + result.result_url"
            :preview-src-list="[baseUrl + result.result_url]"
            style="width: 100%"
            fit="contain"
          />
          <el-empty v-else description="暂无检测结果" />
        </el-card>
      </el-col>

      <!-- 右侧：统计 -->
      <el-col :span="10">
        <el-card shadow="hover" style="margin-bottom: 16px">
          <template #header><span>检测概要</span></template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="检测状态">
              <el-tag :type="result.status === 'done' ? 'success' : 'info'">{{ result.status }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="检出杂草数">
              <span class="highlight">{{ result.weed_count || 0 }}</span> 株
            </el-descriptions-item>
            <el-descriptions-item label="杂草种类">
              {{ uniqueClasses.length }} 种
            </el-descriptions-item>
          </el-descriptions>

          <div style="margin-top: 16px">
            <el-button type="warning" icon="Download" @click="handleDownload">下载 PDF 报告</el-button>
          </div>
        </el-card>

        <!-- 种类统计 -->
        <el-card shadow="hover">
          <template #header><span>杂草种类统计</span></template>
          <el-table :data="classStats" size="small" stripe>
            <el-table-column label="类别" prop="name" />
            <el-table-column label="数量" prop="count" width="80" align="center" />
            <el-table-column label="平均置信度" width="100" align="center">
              <template #default="{ row }">{{ (row.avgConf * 100).toFixed(1) }}%</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 详细检测列表 -->
    <el-card shadow="hover" style="margin-top: 16px">
      <template #header><span>检测明细</span></template>
      <el-table :data="result.detections || []" size="small" stripe max-height="400">
        <el-table-column label="#" type="index" width="50" />
        <el-table-column label="杂草类别" prop="class_name" />
        <el-table-column label="置信度" width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="(row.confidence * 100).toFixed(1)"
              :color="row.confidence > 0.7 ? '#67C23A' : '#E6A23C'"
              :stroke-width="14"
              :text-inside="true"
            />
          </template>
        </el-table-column>
        <el-table-column label="位置 (X, Y)" width="140">
          <template #default="{ row }">{{ row.bbox_x.toFixed(1) }}, {{ row.bbox_y.toFixed(1) }}</template>
        </el-table-column>
        <el-table-column label="尺寸 (W×H)" width="140">
          <template #default="{ row }">{{ row.bbox_w.toFixed(1) }} × {{ row.bbox_h.toFixed(1) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getDetectionsByImage } from '@/api/detection'
import { downloadDetectionReport } from '@/api/stats'

const route = useRoute()
const baseUrl = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'
const imageId = route.params.id
const loading = ref(false)
const result = ref({ detections: [], weed_count: 0, result_url: '', status: '' })

const uniqueClasses = computed(() => {
  const names = new Set((result.value.detections || []).map((d) => d.class_name))
  return [...names]
})

const classStats = computed(() => {
  const map = {}
  for (const d of result.value.detections || []) {
    if (!map[d.class_name]) map[d.class_name] = { name: d.class_name, count: 0, totalConf: 0 }
    map[d.class_name].count++
    map[d.class_name].totalConf += d.confidence
  }
  return Object.values(map)
    .map((i) => ({ ...i, avgConf: i.totalConf / i.count }))
    .sort((a, b) => b.count - a.count)
})

async function fetchData() {
  loading.value = true
  try {
    const res = await getDetectionsByImage(imageId)
    result.value = res.data
  } finally {
    loading.value = false
  }
}

async function handleDownload() {
  try {
    const res = await downloadDetectionReport(imageId)
    const url = window.URL.createObjectURL(new Blob([res]))
    const a = document.createElement('a')
    a.href = url
    a.download = `detection_report_${imageId}.pdf`
    a.click()
    window.URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('下载失败')
  }
}

onMounted(fetchData)
</script>

<style scoped>
.highlight {
  font-size: 28px;
  font-weight: 800;
  background: linear-gradient(135deg, #f59e0b, #d97706);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.detection-page :deep(.el-progress-bar__inner) {
  border-radius: 8px;
}
.detection-page :deep(.el-card) {
  border-radius: 16px !important;
}
.detection-page :deep(.el-image) {
  border-radius: 12px;
  overflow: hidden;
}
</style>
