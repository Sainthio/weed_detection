<template>
  <div class="image-page">
    <!-- 操作栏 -->
    <el-card shadow="never" class="toolbar">
      <el-row :gutter="12" align="middle">
        <el-col :span="6">
          <el-upload
            :show-file-list="false"
            :before-upload="beforeUpload"
            :http-request="handleUpload"
            accept=".jpg,.jpeg,.png,.bmp,.webp"
            multiple
          >
            <el-button type="primary" icon="Upload">上传图片</el-button>
          </el-upload>
        </el-col>
        <el-col :span="6">
          <el-select v-model="uploadFieldId" placeholder="关联地块（可选）" clearable style="width: 100%">
            <el-option v-for="f in fields" :key="f.id" :label="f.name" :value="f.id" />
          </el-select>
        </el-col>
        <el-col :span="12" style="text-align: right">
          <el-select v-model="filterField" placeholder="筛选地块" clearable style="width: 140px; margin-right: 8px" @change="loadImages">
            <el-option v-for="f in fields" :key="f.id" :label="f.name" :value="f.id" />
          </el-select>
          <el-select v-model="filterStatus" placeholder="全部状态" clearable style="width: 140px" @change="loadImages">
            <el-option label="待检测" value="pending" />
            <el-option label="已检测" value="done" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-col>
      </el-row>
    </el-card>

    <!-- 图片列表 -->
    <el-card shadow="never" style="margin-top: 16px">
      <el-table :data="images" v-loading="loading" stripe>
        <el-table-column label="ID" prop="id" width="70" />
        <el-table-column label="预览" width="120">
          <template #default="{ row }">
            <el-image
              :src="baseUrl + row.original_url"
              :preview-src-list="[baseUrl + row.original_url]"
              style="width: 80px; height: 60px"
              fit="cover"
            />
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="上传时间" prop="upload_time" width="180" />
        <el-table-column label="检测结果" width="120">
          <template #default="{ row }">
            <el-image
              v-if="row.result_url"
              :src="baseUrl + row.result_url"
              :preview-src-list="[baseUrl + row.result_url]"
              style="width: 80px; height: 60px"
              fit="cover"
            />
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="260">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'pending'"
              type="success"
              size="small"
              icon="VideoPlay"
              :loading="row._detecting"
              @click="handleDetect(row)"
            >检测</el-button>
            <el-button
              v-if="row.status === 'done'"
              type="primary"
              size="small"
              icon="View"
              @click="$router.push(`/detection/${row.id}`)"
            >查看结果</el-button>
            <el-button
              v-if="row.status === 'done'"
              type="warning"
              size="small"
              icon="Download"
              @click="handleDownloadReport(row.id)"
            >报告</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" size="small" icon="Delete">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="total > 0"
        style="margin-top: 16px; justify-content: flex-end"
        background
        layout="total, prev, pager, next"
        :total="total"
        :page-size="pageSize"
        v-model:current-page="page"
        @current-change="loadImages"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getImages, uploadImage, deleteImage } from '@/api/image'
import { detectImage } from '@/api/detection'
import { downloadDetectionReport } from '@/api/stats'
import { getFields } from '@/api/field'

const baseUrl = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'
const images = ref([])
const fields = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20
const filterStatus = ref('')
const filterField = ref('')
const uploadFieldId = ref('')

function statusType(s) {
  return { pending: 'info', done: 'success', failed: 'danger' }[s] || 'info'
}
function statusText(s) {
  return { pending: '待检测', done: '已检测', failed: '失败' }[s] || s
}

async function loadImages() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (filterStatus.value) params.status = filterStatus.value
    if (filterField.value) params.field_id = filterField.value
    const res = await getImages(params)
    images.value = (res.data.items || []).map((i) => ({ ...i, _detecting: false }))
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

async function loadFields() {
  try {
    const res = await getFields()
    fields.value = res.data || []
  } catch { /* ignore */ }
}

function beforeUpload(file) {
  const isImage = /\.(jpe?g|png|bmp|webp)$/i.test(file.name)
  if (!isImage) {
    ElMessage.error('只能上传 jpg/png/bmp/webp 格式')
    return false
  }
  if (file.size > 20 * 1024 * 1024) {
    ElMessage.error('图片大小不能超过 20MB')
    return false
  }
  return true
}

async function handleUpload({ file }) {
  try {
    await uploadImage(file, uploadFieldId.value || undefined)
    ElMessage.success('上传成功')
    loadImages()
  } catch {
    // 拦截器已处理
  }
}

async function handleDetect(row) {
  row._detecting = true
  try {
    const res = await detectImage(row.id)
    ElMessage.success(`检测完成，发现 ${res.data.weed_count} 株杂草`)
    loadImages()
  } catch {
    // 错误已处理
  } finally {
    row._detecting = false
  }
}

async function handleDelete(id) {
  await deleteImage(id)
  ElMessage.success('已删除')
  loadImages()
}

async function handleDownloadReport(imageId) {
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

onMounted(() => {
  loadImages()
  loadFields()
})
</script>

<style scoped>
.toolbar {
  margin-bottom: 0;
  border-radius: 16px !important;
}
.text-muted {
  color: var(--text-placeholder);
}
.image-page :deep(.el-table) {
  border-radius: 12px;
}
.image-page :deep(.el-image) {
  border-radius: 8px;
  overflow: hidden;
}
</style>
