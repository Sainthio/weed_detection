<template>
  <div class="alert-page">
    <el-row :gutter="20">
      <!-- 预警列表 -->
      <el-col :span="16">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>预警记录</span>
              <div>
                <el-button size="small" @click="handleBatchRead" :disabled="!alerts.some(a => !a.is_read)">全部已读</el-button>
                <el-radio-group v-model="filterRead" size="small" @change="loadAlerts" style="margin-left: 8px">
                  <el-radio-button :value="undefined">全部</el-radio-button>
                  <el-radio-button :value="false">未读</el-radio-button>
                  <el-radio-button :value="true">已读</el-radio-button>
                </el-radio-group>
              </div>
            </div>
          </template>

          <el-table :data="alerts" v-loading="loading" stripe>
            <el-table-column label="状态" width="60">
              <template #default="{ row }">
                <el-badge is-dot :hidden="row.is_read" type="danger">
                  <el-icon :size="18" :color="row.is_read ? '#c0c4cc' : '#F56C6C'"><Bell /></el-icon>
                </el-badge>
              </template>
            </el-table-column>
            <el-table-column label="类型" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="row.alert_type === 'harmful' ? 'danger' : 'warning'" size="small">
                  {{ row.alert_type === 'harmful' ? '高危杂草' : '密度超标' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="关联地块" width="120">
              <template #default="{ row }">
                <span v-if="row.field_name">{{ row.field_name }}</span>
                <span v-else style="color: #c0c4cc">未关联</span>
              </template>
            </el-table-column>
            <el-table-column label="预警消息" prop="message" show-overflow-tooltip />
            <el-table-column label="杂草数" prop="weed_count" width="80" align="center" />
            <el-table-column label="时间" prop="created_at" width="160" />
            <el-table-column label="操作" width="160">
              <template #default="{ row }">
                <el-button
                  v-if="!row.is_read"
                  size="small"
                  type="primary"
                  @click="handleMarkRead(row)"
                >已读</el-button>
                <el-button
                  v-if="row.image_id"
                  size="small"
                  icon="View"
                  @click="$router.push(`/detection/${row.image_id}`)"
                >查看</el-button>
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
            @current-change="loadAlerts"
          />
        </el-card>
      </el-col>

      <!-- 预警设置 -->
      <el-col :span="8">
        <el-card shadow="never">
          <template #header><span>预警设置</span></template>

          <el-form label-position="top">
            <el-form-item label="杂草密度阈值（超过则触发预警）">
              <el-input-number
                v-model="settingForm.density_threshold"
                :min="1"
                :max="100"
                style="width: 100%"
              />
            </el-form-item>
            <el-form-item label="启用预警">
              <el-switch v-model="settingForm.enabled" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingSetting" @click="handleSaveSetting">
                保存设置
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />
          <div class="tip">
            <p><strong>预警类型说明：</strong></p>
            <p>🟡 <strong>密度超标</strong>：单张图片检出杂草数量超过设定阈值时触发</p>
            <p>🔴 <strong>高危杂草</strong>：检测到长芒苋、豚草等入侵性强的高危杂草时自动触发</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getAlerts, markAlertRead, getAlertSettings, saveAlertSetting } from '@/api/alert'
import request from '@/utils/request'

const alerts = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20
const filterRead = ref(undefined)

const settingForm = reactive({ density_threshold: 5, enabled: true })
const savingSetting = ref(false)

async function loadAlerts() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (filterRead.value !== undefined) params.is_read = filterRead.value
    const res = await getAlerts(params)
    alerts.value = res.data.items || []
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

async function handleMarkRead(row) {
  await markAlertRead(row.id)
  row.is_read = true
  ElMessage.success('已标记已读')
}

async function handleBatchRead() {
  try {
    await request.put('/alerts/batch-read')
    ElMessage.success('已全部标记为已读')
    loadAlerts()
  } catch {
    // 拦截器已处理
  }
}

async function loadSettings() {
  try {
    const res = await getAlertSettings()
    const list = res.data || []
    if (list.length > 0) {
      settingForm.density_threshold = list[0].density_threshold
      settingForm.enabled = list[0].enabled
    }
  } catch {
    // 使用默认值
  }
}

async function handleSaveSetting() {
  savingSetting.value = true
  try {
    await saveAlertSetting({
      density_threshold: settingForm.density_threshold,
      enabled: settingForm.enabled,
    })
    ElMessage.success('设置已保存')
  } finally {
    savingSetting.value = false
  }
}

onMounted(() => {
  loadAlerts()
  loadSettings()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.tip {
  font-size: 13px;
  color: #909399;
  line-height: 1.6;
}
</style>
