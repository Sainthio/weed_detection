<template>
  <div class="field-page">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>田间地块管理</span>
          <el-button type="primary" icon="Plus" @click="openDialog()">新增地块</el-button>
        </div>
      </template>

      <el-table :data="fields" v-loading="loading" stripe>
        <el-table-column label="ID" prop="id" width="70" />
        <el-table-column label="地块名称" prop="name" />
        <el-table-column label="位置" prop="location" />
        <el-table-column label="面积(亩)" prop="area" width="100" />
        <el-table-column label="作物类型" prop="crop_type" width="100" />
        <el-table-column label="描述" prop="description" show-overflow-tooltip />
        <el-table-column label="创建时间" prop="created_at" width="180" />
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="success" icon="DataAnalysis" @click="showStats(row)">统计</el-button>
            <el-button size="small" icon="Edit" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" type="warning" icon="Download" @click="handleReport(row.id)">报告</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button size="small" type="danger" icon="Delete">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑地块' : '新增地块'" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="如：南疆1号棉田" />
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="form.location" placeholder="如：新疆库尔勒" />
        </el-form-item>
        <el-form-item label="面积(亩)">
          <el-input-number v-model="form.area" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="作物类型">
          <el-input v-model="form.crop_type" placeholder="棉花" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>

    <!-- 地块统计抽屉 -->
    <el-drawer v-model="statsVisible" :title="statsField?.name + ' — 杂草检测统计'" size="520px">
      <div v-loading="statsLoading">
        <template v-if="statsData">
          <!-- 概览 -->
          <el-row :gutter="16" style="margin-bottom: 20px">
            <el-col :span="8">
              <el-statistic title="检测图片数" :value="statsData.total_images" />
            </el-col>
            <el-col :span="8">
              <el-statistic title="检出杂草总数" :value="statsData.total_detections" />
            </el-col>
            <el-col :span="8">
              <el-statistic title="杂草种类数" :value="Object.keys(statsData.weed_distribution || {}).length" />
            </el-col>
          </el-row>

          <!-- 杂草分布 -->
          <el-card shadow="never" style="margin-bottom: 16px" v-if="statsData.weed_distribution && Object.keys(statsData.weed_distribution).length">
            <template #header><span>杂草种类分布</span></template>
            <div ref="chartRef" style="height: 260px"></div>
          </el-card>

          <!-- 最近检测记录 -->
          <el-card shadow="never" v-if="statsData.recent_detections && statsData.recent_detections.length">
            <template #header><span>最近检测记录</span></template>
            <el-table :data="statsData.recent_detections" size="small" stripe>
              <el-table-column label="图片ID" prop="image_id" width="80" />
              <el-table-column label="杂草类别" prop="class_name" />
              <el-table-column label="置信度" prop="confidence" width="90">
                <template #default="{ row }">{{ (row.confidence * 100).toFixed(1) }}%</template>
              </el-table-column>
              <el-table-column label="时间" prop="detect_time" width="160" />
            </el-table>
          </el-card>

          <el-empty v-if="!statsData.total_images" description="该地块暂无检测数据" />
        </template>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { getFields, createField, updateField, deleteField, getFieldStats } from '@/api/field'
import { downloadFieldReport } from '@/api/stats'
import * as echarts from 'echarts'

const fields = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const saving = ref(false)
const editingId = ref(null)
const formRef = ref(null)
const chartRef = ref(null)

// 统计相关
const statsVisible = ref(false)
const statsLoading = ref(false)
const statsField = ref(null)
const statsData = ref(null)
let chartInstance = null

const form = reactive({
  name: '',
  location: '',
  area: null,
  crop_type: '棉花',
  description: '',
})

const rules = {
  name: [{ required: true, message: '请输入地块名称', trigger: 'blur' }],
}

function openDialog(row) {
  editingId.value = row?.id || null
  if (row) {
    Object.assign(form, { name: row.name, location: row.location, area: row.area, crop_type: row.crop_type, description: row.description })
  } else {
    Object.assign(form, { name: '', location: '', area: null, crop_type: '棉花', description: '' })
  }
  dialogVisible.value = true
}

async function loadFields() {
  loading.value = true
  try {
    const res = await getFields()
    fields.value = res.data || []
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
      await updateField(editingId.value, form)
      ElMessage.success('更新成功')
    } else {
      await createField(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadFields()
  } finally {
    saving.value = false
  }
}

async function handleDelete(id) {
  await deleteField(id)
  ElMessage.success('已删除')
  loadFields()
}

async function handleReport(fieldId) {
  try {
    const res = await downloadFieldReport(fieldId)
    const url = window.URL.createObjectURL(new Blob([res]))
    const a = document.createElement('a')
    a.href = url
    a.download = `field_report_${fieldId}.pdf`
    a.click()
    window.URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('下载失败')
  }
}

async function showStats(row) {
  statsField.value = row
  statsData.value = null
  statsVisible.value = true
  statsLoading.value = true
  try {
    const res = await getFieldStats(row.id)
    statsData.value = res.data || {}
    // 渲染饼图
    await nextTick()
    if (chartRef.value && statsData.value.weed_distribution) {
      if (chartInstance) chartInstance.dispose()
      chartInstance = echarts.init(chartRef.value)
      const dist = statsData.value.weed_distribution
      chartInstance.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}株 ({d}%)' },
        series: [{
          type: 'pie',
          radius: ['35%', '65%'],
          data: Object.entries(dist).map(([name, value]) => ({ name, value })),
          label: { formatter: '{b}\n{d}%' },
        }],
      })
    }
  } catch {
    ElMessage.error('获取统计数据失败')
  } finally {
    statsLoading.value = false
  }
}

onMounted(loadFields)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
