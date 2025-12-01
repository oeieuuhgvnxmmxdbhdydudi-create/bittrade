<template>
  <div class="kline-chart">
    <el-card class="header-card">
      <div class="stock-info">
        <h2>{{ stockInfo.name }} ({{ stockInfo.ts_code }})</h2>
        <div class="date-range">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            @change="handleDateChange"
          />
          <el-button type="primary" @click="loadData" :loading="loading">
            <el-icon><Refresh /></el-icon>
            刷新数据
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="chart-card">
      <div ref="chartRef" class="chart-container"></div>
    </el-card>

    <el-card class="data-card">
      <el-table :data="klineData.slice(0, 100)" stripe max-height="400">
        <el-table-column prop="trade_date" label="日期" width="120" />
        <el-table-column prop="open" label="开盘" width="100" />
        <el-table-column prop="high" label="最高" width="100" />
        <el-table-column prop="low" label="最低" width="100" />
        <el-table-column prop="close" label="收盘" width="100" />
        <el-table-column prop="volume" label="成交量" />
        <el-table-column prop="amount" label="成交额" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { dataAPI } from '@/utils/api'

const route = useRoute()
const tsCode = route.params.code

const chartRef = ref(null)
const chart = ref(null)
const loading = ref(false)
const stockInfo = ref({
  ts_code: tsCode,
  name: '加载中...'
})
const klineData = ref([])
const dateRange = ref([])

// 初始化日期范围（最近一年）
const initDateRange = () => {
  const endDate = new Date()
  const startDate = new Date()
  startDate.setFullYear(startDate.getFullYear() - 1)
  
  dateRange.value = [
    startDate.toISOString().split('T')[0],
    endDate.toISOString().split('T')[0]
  ]
}

const loadStockInfo = async () => {
  try {
    const data = await dataAPI.getStock(tsCode)
    stockInfo.value = data
  } catch (error) {
    ElMessage.error('加载股票信息失败')
  }
}

const loadData = async () => {
  if (!dateRange.value || dateRange.value.length !== 2) {
    ElMessage.warning('请选择日期范围')
    return
  }
  
  loading.value = true
  try {
    // 先尝试从数据库获取
    let data = await dataAPI.getKLine(tsCode, dateRange.value[0], dateRange.value[1])
    
    // 如果没有数据，尝试更新
    if (!data || data.length === 0) {
      ElMessage.info('正在下载数据，请稍候...')
      await dataAPI.updateKLine(tsCode, dateRange.value[0], dateRange.value[1])
      data = await dataAPI.getKLine(tsCode, dateRange.value[0], dateRange.value[1])
    }
    
    klineData.value = data
    renderChart(data)
  } catch (error) {
    ElMessage.error('加载K线数据失败')
  } finally {
    loading.value = false
  }
}

const renderChart = (data) => {
  if (!chartRef.value || !data || data.length === 0) return
  
  if (!chart.value) {
    chart.value = echarts.init(chartRef.value)
  }
  
  // 准备数据
  const dates = data.map(item => item.trade_date)
  const values = data.map(item => [
    item.open,
    item.close,
    item.low,
    item.high
  ])
  const volumes = data.map(item => item.volume)
  
  const option = {
    title: {
      text: `${stockInfo.value.name} K线图`,
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['K线', '成交量'],
      top: 30
    },
    grid: [
      {
        left: '10%',
        right: '10%',
        top: '15%',
        height: '50%'
      },
      {
        left: '10%',
        right: '10%',
        top: '70%',
        height: '15%'
      }
    ],
    xAxis: [
      {
        type: 'category',
        data: dates,
        scale: true,
        boundaryGap: false,
        axisLine: { onZero: false },
        splitLine: { show: false },
        min: 'dataMin',
        max: 'dataMax'
      },
      {
        type: 'category',
        gridIndex: 1,
        data: dates,
        scale: true,
        boundaryGap: false,
        axisLine: { onZero: false },
        axisTick: { show: false },
        splitLine: { show: false },
        axisLabel: { show: false },
        min: 'dataMin',
        max: 'dataMax'
      }
    ],
    yAxis: [
      {
        scale: true,
        splitArea: {
          show: true
        }
      },
      {
        scale: true,
        gridIndex: 1,
        splitNumber: 2,
        axisLabel: { show: false },
        axisLine: { show: false },
        axisTick: { show: false },
        splitLine: { show: false }
      }
    ],
    dataZoom: [
      {
        type: 'inside',
        xAxisIndex: [0, 1],
        start: 0,
        end: 100
      },
      {
        show: true,
        xAxisIndex: [0, 1],
        type: 'slider',
        top: '90%',
        start: 0,
        end: 100
      }
    ],
    series: [
      {
        name: 'K线',
        type: 'candlestick',
        data: values,
        itemStyle: {
          color: '#ef5350',
          color0: '#26a69a',
          borderColor: '#ef5350',
          borderColor0: '#26a69a'
        }
      },
      {
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: volumes,
        itemStyle: {
          color: function(params) {
            const dataIndex = params.dataIndex
            if (dataIndex === 0) return '#26a69a'
            return values[dataIndex][1] > values[dataIndex][0] ? '#ef5350' : '#26a69a'
          }
        }
      }
    ]
  }
  
  chart.value.setOption(option)
}

const handleDateChange = () => {
  loadData()
}

// 响应式调整图表大小
const handleResize = () => {
  if (chart.value) {
    chart.value.resize()
  }
}

onMounted(() => {
  initDateRange()
  loadStockInfo()
  loadData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (chart.value) {
    chart.value.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.kline-chart {
  max-width: 1400px;
  margin: 0 auto;
}

.header-card {
  margin-bottom: 20px;
}

.stock-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stock-info h2 {
  margin: 0;
  color: #303133;
}

.date-range {
  display: flex;
  gap: 10px;
}

.chart-card {
  margin-bottom: 20px;
}

.chart-container {
  width: 100%;
  height: 600px;
}

.data-card {
  background: white;
}
</style>
