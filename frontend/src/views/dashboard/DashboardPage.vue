<template>
  <div class="dashboard">
    <!-- 概览卡片 -->
    <el-row :gutter="20" class="overview-row">
      <el-col :span="6" v-for="card in overviewCards" :key="card.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" :style="{ background: card.color }">
            <el-icon :size="28" color="#fff"><component :is="card.icon" /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ card.value }}</div>
            <div class="stat-label">{{ card.label }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="14">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>检测趋势</span>
              <el-radio-group v-model="trendDays" size="small" @change="fetchTrend">
                <el-radio-button :value="7">近7天</el-radio-button>
                <el-radio-button :value="30">近30天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="trendChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card shadow="hover">
          <template #header><span>杂草种类分布</span></template>
          <div ref="pieChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getOverview, getTrend, getWeedDistribution } from '@/api/stats'

const trendDays = ref(7)
const trendChartRef = ref(null)
const pieChartRef = ref(null)
let trendChart = null
let pieChart = null

const overviewCards = reactive([
  { label: '图像总数', value: 0, icon: 'Picture', color: '#16a34a' },
  { label: '已检测', value: 0, icon: 'Finished', color: '#22c55e' },
  { label: '检出杂草', value: 0, icon: 'Warning', color: '#eab308' },
  { label: '未读预警', value: 0, icon: 'Bell', color: '#ef4444' },
])

async function fetchOverview() {
  try {
    const res = await getOverview()
    const d = res.data
    overviewCards[0].value = d.image_count
    overviewCards[1].value = d.done_count
    overviewCards[2].value = d.detection_count
    overviewCards[3].value = d.unread_alert_count
  } catch {
    // 静默
  }
}

async function fetchTrend() {
  try {
    const res = await getTrend(trendDays.value)
    const dates = res.data.map((i) => i.date)
    const counts = res.data.map((i) => i.count)

    trendChart?.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: dates },
      yAxis: { type: 'value', minInterval: 1 },
      series: [{
        name: '上传图像数',
        type: 'line',
        smooth: true,
        data: counts,
        areaStyle: { opacity: 0.15 },
        itemStyle: { color: '#22c55e' },
      }],
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    })
  } catch {
    // 静默
  }
}

async function fetchDistribution() {
  try {
    const res = await getWeedDistribution()
    const pieData = res.data.map((i) => ({ name: i.class_name, value: i.count }))

    pieChart?.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      legend: { orient: 'vertical', right: 10, top: 'center', textStyle: { fontSize: 12 } },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: true,
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
        data: pieData.length ? pieData : [{ name: '暂无数据', value: 0 }],
      }],
    })
  } catch {
    // 静默
  }
}

function handleResize() {
  trendChart?.resize()
  pieChart?.resize()
}

onMounted(async () => {
  await fetchOverview()
  await nextTick()
  trendChart = echarts.init(trendChartRef.value)
  pieChart = echarts.init(pieChartRef.value)
  fetchTrend()
  fetchDistribution()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  pieChart?.dispose()
})
</script>

<style scoped>
.overview-row .el-col {
  margin-bottom: 0;
}

.stat-card {
  display: flex;
  align-items: center;
}
.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  padding: 20px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}
.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a2e1f;
}
.stat-label {
  font-size: 13px;
  color: #7a9484;
  margin-top: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
