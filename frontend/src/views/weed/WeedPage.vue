<template>
  <div class="weed-page">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>杂草知识库</span>
          <el-button v-if="userStore.isAdmin" type="primary" icon="Plus" @click="openDialog()">新增物种</el-button>
        </div>
      </template>

      <!-- 卡片展示 -->
      <el-row :gutter="16">
        <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="item in species" :key="item.id" style="margin-bottom: 16px">
          <el-card shadow="hover" class="species-card" @click="showDetail(item)">
            <el-image
              :src="item.image_url ? baseUrl + item.image_url : defaultImg"
              style="width: 100%; height: 160px"
              fit="cover"
            />
            <div class="species-info">
              <h4>{{ item.name_cn }}</h4>
              <p class="en-name">{{ item.name_en }}</p>
              <p v-if="item.family" class="family">{{ item.family }}</p>
            </div>
            <div v-if="userStore.isAdmin" class="card-actions" @click.stop>
              <el-button size="small" icon="Edit" @click="openDialog(item)">编辑</el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-empty v-if="species.length === 0 && !loading" description="暂无杂草数据，请管理员添加" />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" :title="detailItem?.name_cn" width="600px">
      <el-descriptions :column="1" border v-if="detailItem">
        <el-descriptions-item label="中文名">{{ detailItem.name_cn }}</el-descriptions-item>
        <el-descriptions-item label="英文名">{{ detailItem.name_en }}</el-descriptions-item>
        <el-descriptions-item label="拉丁学名">{{ detailItem.name_latin || '-' }}</el-descriptions-item>
        <el-descriptions-item label="科属">{{ detailItem.family || '-' }}</el-descriptions-item>
        <el-descriptions-item label="形态特征">{{ detailItem.description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="危害说明">{{ detailItem.harm_description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="防治建议">{{ detailItem.control_methods || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="formVisible" :title="editingId ? '编辑杂草物种' : '新增杂草物种'" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="中文名" prop="name_cn">
          <el-input v-model="form.name_cn" />
        </el-form-item>
        <el-form-item label="英文名" prop="name_en">
          <el-input v-model="form.name_en" />
        </el-form-item>
        <el-form-item label="拉丁名">
          <el-input v-model="form.name_latin" />
        </el-form-item>
        <el-form-item label="科属">
          <el-input v-model="form.family" />
        </el-form-item>
        <el-form-item label="形态特征">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="危害说明">
          <el-input v-model="form.harm_description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="防治建议">
          <el-input v-model="form.control_methods" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="图片URL">
          <el-input v-model="form.image_url" placeholder="/uploads/xxx.jpg" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user'
import { getWeedSpecies, createWeedSpecies, updateWeedSpecies } from '@/api/weed'

const userStore = useUserStore()
const baseUrl = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'
const defaultImg = 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect fill="%2367C23A" width="100" height="100" rx="8"/><text x="50" y="55" text-anchor="middle" fill="white" font-size="14">🌿</text></svg>'

const species = ref([])
const loading = ref(false)
const detailVisible = ref(false)
const detailItem = ref(null)
const formVisible = ref(false)
const saving = ref(false)
const editingId = ref(null)
const formRef = ref(null)

const form = reactive({
  name_cn: '', name_en: '', name_latin: '', family: '',
  description: '', harm_description: '', control_methods: '', image_url: '',
})

const rules = {
  name_cn: [{ required: true, message: '请输入中文名', trigger: 'blur' }],
  name_en: [{ required: true, message: '请输入英文名', trigger: 'blur' }],
}

function showDetail(item) {
  detailItem.value = item
  detailVisible.value = true
}

function openDialog(row) {
  editingId.value = row?.id || null
  if (row) {
    Object.keys(form).forEach((k) => { form[k] = row[k] || '' })
  } else {
    Object.keys(form).forEach((k) => { form[k] = '' })
  }
  formVisible.value = true
}

async function loadSpecies() {
  loading.value = true
  try {
    const res = await getWeedSpecies()
    species.value = res.data || []
  } finally {
    loading.value = false
  }
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    if (editingId.value) {
      await updateWeedSpecies(editingId.value, form)
      ElMessage.success('更新成功')
    } else {
      await createWeedSpecies(form)
      ElMessage.success('创建成功')
    }
    formVisible.value = false
    loadSpecies()
  } finally {
    saving.value = false
  }
}

onMounted(loadSpecies)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}
.species-card {
  cursor: pointer;
  transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.35s ease;
  border-radius: 16px !important;
  overflow: hidden;
}
.species-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 16px 40px rgba(20, 83, 45, 0.12) !important;
}
.species-card :deep(.el-card__body) {
  padding: 0;
}
.species-info {
  padding: 14px 16px;
}
.species-info h4 {
  margin: 0 0 4px;
  font-size: 16px;
  color: var(--text-primary);
  font-weight: 600;
}
.en-name {
  font-size: 12px;
  color: var(--text-secondary);
  font-style: italic;
}
.family {
  font-size: 12px;
  color: var(--green-600);
  margin-top: 6px;
  padding: 2px 8px;
  background: var(--green-50);
  border-radius: 10px;
  display: inline-block;
}
.card-actions {
  padding: 0 16px 14px;
}
.weed-page :deep(.el-card) {
  border-radius: 16px !important;
}
</style>
