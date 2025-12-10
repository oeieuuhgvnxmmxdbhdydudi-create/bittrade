<template>
  <div class="strategy-compare">
    <el-card class="modern-card">
      <template #header>
        <div class="card-header">
          <span class="title">多策略对比分析</span>
          <el-tag type="success" effect="dark">Beta</el-tag>
        </div>
      </template>

      <!-- 配置区域 -->
      <div class="config-section">
        <el-form :inline="true" :model="form" class="demo-form-inline">
          <el-form-item label="股票代码">
            <el-input v-model="form.stockCode" placeholder="例如: 000001" clearable />
          </el-form-item>
          
          <el-form-item label="回测区间">
            <el-date-picker
              v-model="form.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              :shortcuts="dateShortcuts"
            />
          </el-form-item>
          
          <el-form-item label="初始资金">
            <el-input-number v-model="form.initialCapital" :step="10000" />
          </el-form-item>
          
          <el-form-item>
            <el-button type="primary" @click="startComparison" :loading="loading">
              开始对比
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 策略选择 -->
        <div class="strategy-select">
          <div class="section-label">选择策略 (至少2个):</div>
          <el-checkbox-group v-model="form.selectedStrategies">
            <el-checkbox 
              v-for="strategy in availableStrategies" 
              :key="strategy.id" 
              :label="strategy.id" 
              border
            >
              {{ strategy.name }} ({{ strategy.type }})
            </el-checkbox>
          </el-checkbox-group>
        </div>
      </div>

      <!-- 结果展示区域 -->
      <div v-if="comparisonResult" class="result-section">
        <!-- 收益率曲线图 -->
        <div class="chart-container glass" ref="chartRef"></div>

        <!-- 性能指标排名 -->
        <div class="metrics-table">
          <h3>📈 策略性能排名</h3>
          <el-table :data="comparisonResult.ranking" style="width: 100%" :default-sort="{ prop: 'total_return', order: 'descending' }">
            <el-table-column prop="rank" label="排名" width="80" align="center">
              <template #default="scope">
                <div class="rank-badge" :class="'rank-' + scope.row.rank">
                  {{ scope.row.rank }}
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="strategy_name" label="策略名称" width="180" />
            <el-table-column prop="total_return" label="总收益率" sortable>
              <template #default="scope">
                <span :class="scope.row.total_return >= 0 ? 'text-red' : 'text-green'">
                  {{ (scope.row.total_return * 100).toFixed(2) }}%
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="annual_return" label="年化收益" sortable>
              <template #default="scope">
                {{ (scope.row.annual_return * 100).toFixed(2) }}%
              </template>
            </el-table-column>
            <el-table-column prop="sharpe_ratio" label="夏普比率" sortable>
              <template #default="scope">
                {{ scope.row.sharpe_ratio.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="max_drawdown" label="最大回撤" sortable>
              <template #default="scope">
                <span class="text-green">{{ (scope.row.max_drawdown * 100).toFixed(2) }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="win_rate" label="胜率" sortable>
              <template #default="scope">
                {{ (scope.row.win_rate * 100).toFixed(2) }}%
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
      
      <el-empty v-else description="请选择策略并开始对比" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const loading = ref(false)
const chartRef = ref(null)
const chartInstance = ref(null)
const availableStrategies = ref([])
const comparisonResult = ref(null)

const form = ref({
  stockCode: '000001',
  dateRange: [
    dayjs().subtract(1, 'year').format('YYYY-MM-DD'),
    dayjs().format('YYYY-MM-DD')
  ],
  initialCapital: 100000,
  selectedStrategies: []
})

const dateShortcuts = [
  { text: '最近一月', value: () => [dayjs().subtract(1, 'month').toDate(), dayjs().toDate()] },
  { text: '最近半年', value: () => [dayjs().subtract(6, 'month').toDate(), dayjs().toDate()] },
  { text: '最近一年', value: () => [dayjs().subtract(1, 'year').toDate(), dayjs().toDate()] },
  { text: '最近三年', value: () => [dayjs().subtract(3, 'year').toDate(), dayjs().toDate()] },
]

// 获取可用策略
const fetchStrategies = async () => {
  try {
    const response = await axios.get('http://localhost:8000/api/strategies')
    availableStrategies.value = response.data
  } catch (error) {
    ElMessage.error('获取策略列表失败')
  }
}

// 开始对比
const startComparison = async () => {
  if (form.value.selectedStrategies.length < 2) {
    ElMessage.warning('请至少选择2个策略进行对比')
    return
  }
  
  if (!form.value.stockCode) {
    ElMessage.warning('请输入股票代码')
    return
  }

  loading.value = true
  try {
    const response = await axios.post('http://localhost:8000/api/compare/strategies', {
      strategy_ids: form.value.selectedStrategies,
      stock_code: form.value.stockCode,
      start_date: form.value.dateRange[0],
      end_date: form.value.dateRange[1],
      initial_capital: form.value.initialCapital
    })
    
    if (response.data.success) {
      comparisonResult.value = response.data.data
      nextTick(() => {
        initChart()
      })
      ElMessage.success('对比完成')
    } else {
      ElMessage.error(response.data.message || '对比失败')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('请求失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

// 初始化图表
const initChart = () => {
  if (!chartRef.value || !comparisonResult.value) return
  
  if (chartInstance.value) {
    chartInstance.value.dispose()
  }
  
  chartInstance.value = echarts.init(chartRef.value)
  
  const strategies = comparisonResult.value.strategies
  const dates = strategies[0].result.result_data.dates || [] // 假设所有策略日期一致
  
  // 构建Series
  const series = strategies.map(item => {
    // 提取每日总资产
    const history = item.result.result_data.history || []
    const data = history.map(h => h.total_assets)
    
    return {
      name: item.strategy_name,
      type: 'line',
      smooth: true,
      showSymbol: false,
      data: data,
      lineStyle: { width: 3 }
    }
  })
  
  // 添加基准（初始资金）
  series.push({
    name: '初始资金',
    type: 'line',
    data: new Array(dates.length).fill(form.value.initialCapital),
    lineStyle: { type: 'dashed', color: '#999' },
    showSymbol: false
  })

  const option = {
    title: { text: '多策略收益曲线对比', left: 'center' },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: strategies.map(s => s.strategy_name).concat(['初始资金']),
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates.map(d => d.substring(0, 10))
    },
    yAxis: {
      type: 'value',
      name: '总资产',
      scale: true
    },
    dataZoom: [
      { type: 'inside', start: 0, end: 100 },
      { type: 'slider', start: 0, end: 100 }
    ],
    series: series
  }
  
  chartInstance.value.setOption(option)
}

// 监听窗口大小变化
window.addEventListener('resize', () => {
  chartInstance.value?.resize()
})

onMounted(() => {
  fetchStrategies()
})
</script>

<style scoped>
.strategy-compare {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title {
  font-size: 1.2rem;
  font-weight: bold;
}

.config-section {
  margin-bottom: 30px;
  padding: 20px;
  background: var(--bg-color);
  border-radius: var(--radius-md);
}

.strategy-select {
  margin-top: 20px;
}

.section-label {
  margin-bottom: 10px;
  font-weight: 500;
  color: var(--text-secondary);
}

.chart-container {
  height: 500px;
  width: 100%;
  margin-bottom: 30px;
  padding: 20px;
  border-radius: var(--radius-lg);
}

.metrics-table {
  margin-top: 20px;
}

.rank-badge {
  width: 24px;
  height: 24px;
  line-height: 24px;
  border-radius: 50%;
  background: #e2e8f0;
  color: #64748b;
  font-weight: bold;
  margin: 0 auto;
}

.rank-1 { background: #fee2e2; color: #ef4444; } /* Gold-ish/Red for #1 */
.rank-2 { background: #ffedd5; color: #f97316; }
.rank-3 { background: #fef3c7; color: #f59e0b; }

.text-red { color: #ef4444; font-weight: bold; }
.text-green { color: #10b981; font-weight: bold; }
</style>
