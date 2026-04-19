<template>
  <div class="model-page">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>模型管理</span>
          <el-button v-if="userStore.isAdmin" type="primary" icon="Upload" @click="uploadVisible = true">
            上传模型
          </el-button>
        </div>
      </template>

      <el-table :data="models" v-loading="loading" stripe>
        <el-table-column label="ID" prop="id" width="60" />
        <el-table-column label="模型名称" prop="name" />
        <el-table-column label="版本" prop="version" width="100" />
        <el-table-column label="类型" prop="model_type" width="100" />
        <el-table-column label="mAP@0.5" width="100">
          <template #default="{ row }">{{ row.map50 ? (row.map50 * 100).toFixed(1) + '%' : '-' }}</template>
        </el-table-column>
        <el-table-column label="mAP@0.5:0.95" width="120">
          <template #default="{ row }">{{ row.map50_95 ? (row.map50_95 * 100).toFixed(1) + '%' : '-' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_active" type="success" effect="dark">已激活</el-tag>
            <el-tag v-else type="info">未激活</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="描述" prop="description" show-overflow-tooltip />
        <el-table-column label="创建时间" prop="created_at" width="180" />
        <el-table-column v-if="userStore.isAdmin" label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="!row.is_active"
              type="success"
              size="small"
              @click="handleActivate(row.id)"
            >激活</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 上传模型对话框 -->
    <el-dialog v-model="uploadVisible" title="上传模型权重" width="500px">
      <el-form ref="uploadFormRef" :model="uploadForm" :rules="uploadRules" label-width="100px">
        <el-form-item label="模型名称" prop="name">
          <el-input v-model="uploadForm.name" placeholder="如：YOLOv8n-CottonWeed" />
        </el-form-item>
        <el-form-item label="版本">
          <el-input v-model="uploadForm.version" placeholder="如：v1.0" />
        </el-form-item>
        <el-form-item label="模型类型">
          <el-select v-model="uploadForm.model_type" style="width: 100%">
            <el-option label="YOLOv8" value="yolov8" />
            <el-option label="YOLOv8-改进" value="yolov8-improved" />
          </el-select>
        </el-form-item>
        <el-form-item label="mAP@0.5">
          <el-input-number v-model="uploadForm.map50" :min="0" :max="1" :step="0.01" :precision="4" style="width: 100%" />
        </el-form-item>
        <el-form-item label="mAP@0.5:0.95">
          <el-input-number v-model="uploadForm.map50_95" :min="0" :max="1" :step="0.01" :precision="4" style="width: 100%" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="uploadForm.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="权重文件" prop="file">
          <el-upload
            ref="fileUploadRef"
            :auto-upload="false"
            :limit="1"
            accept=".pt,.onnx,.engine"
            :on-change="(f) => (uploadForm.file = f.raw)"
          >
            <el-button icon="Upload">选择文件 (.pt)</el-button>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="uploadVisible = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="handleUploadModel">上传</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user'
import { getModels, uploadModel, activateModel } from '@/api/model'

const userStore = useUserStore()
const models = ref([])
const loading = ref(false)
const uploadVisible = ref(false)
const uploading = ref(false)
const uploadFormRef = ref(null)

const uploadForm = reactive({
  name: '',
  version: '',
  model_type: 'yolov8',
  map50: null,
  map50_95: null,
  description: '',
  file: null,
})

const uploadRules = {
  name: [{ required: true, message: '请输入模型名称', trigger: 'blur' }],
}

async function loadModels() {
  loading.value = true
  try {
    const res = await getModels()
    models.value = res.data || []
  } finally {
    loading.value = false
  }
}

async function handleActivate(id) {
  await activateModel(id)
  ElMessage.success('激活成功')
  loadModels()
}

async function handleUploadModel() {
  const valid = await uploadFormRef.value.validate().catch(() => false)
  if (!valid) return
  if (!uploadForm.file) {
    ElMessage.error('请选择模型文件')
    return
  }

  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('file', uploadForm.file)
    fd.append('name', uploadForm.name)
    if (uploadForm.version) fd.append('version', uploadForm.version)
    fd.append('model_type', uploadForm.model_type)
    if (uploadForm.map50 != null) fd.append('map50', uploadForm.map50)
    if (uploadForm.map50_95 != null) fd.append('map50_95', uploadForm.map50_95)
    if (uploadForm.description) fd.append('description', uploadForm.description)

    await uploadModel(fd)
    ElMessage.success('上传成功')
    uploadVisible.value = false
    loadModels()
  } finally {
    uploading.value = false
  }
}

onMounted(loadModels)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
