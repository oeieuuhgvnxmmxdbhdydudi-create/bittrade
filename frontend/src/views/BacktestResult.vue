<template>
  <div class="backtest-result">
    <el-card class="header-card">
      <h2>回测结果</h2>
    </el-card>

    <el-card class="list-card">
      <el-table
        :data="results"
        v-loading="loading"
        stripe
        @row-click="viewDetail"
        :row-style="{ cursor: 'pointer' }"
      >
        <el-table-column prop="stock_code" label="股票代码" width="120" />
        <el-table-column label="策略" width="150">
          <template #default="{ row }">
            {{ getStrategyName(row.strategy_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="start_date" label="开始日期" width="120" />
        <el-table-column prop="end_date" label="结束日期" width="120" />
        <el-table-column label="总收益率" width="120">
          <template #default="{ row }">
            <span :class="row.total_return >= 0 ? 'profit' : 'loss'">
              {{ (row.total_return * 100).toFixed(2) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="年化收益" width="120">
          <template #default="{ row }">
            <span :class="row.annual_return >= 0 ? 'profit' : 'loss'">
              {{ (row.annual_return * 100).toFixed(2) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="最大回撤" width="120">
          <template #default="{ row }">
            <span class="loss">
              {{ (row.max_drawdown * 100).toFixed(2) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="夏普比率" width="100">
          <template #default="{ row }">
            {{ row.sharpe_ratio.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column label="胜率" width="100">
          <template #default="{ row }">
            {{ (row.win_rate * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column prop="trades_count" label="交易次数" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        style="margin-top: 20px; justify-content: center"
        @current-change="loadResults"
        @size-change="loadResults"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      title="回测详情"
      width="90%"
      top="5vh"
    >
      <div v-if="currentDetail">
        <!-- 绩效指标 -->
        <el-row :gutter="20" class="metrics">
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">初始资金</div>
              <div class="metric-value">¥{{ currentDetail.initial_capital.toLocaleString() }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">最终资金</div>
              <div class="metric-value">¥{{ currentDetail.final_capital.toLocaleString() }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">总收益率</div>
              <div class="metric-value" :class="currentDetail.total_return >= 0 ? 'profit' : 'loss'">
                {{ (currentDetail.total_return * 100).toFixed(2) }}%
              </div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">年化收益率</div>
              <div class="metric-value" :class="currentDetail.annual_return >= 0 ? 'profit' : 'loss'">
                {{ (currentDetail.annual_return * 100).toFixed(2) }}%
              </div>
            </div>
          </el-col>
        </el-row>

        <el-row :gutter="20" class="metrics">
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">最大回撤</div>
              <div class="metric-value loss">
                {{ (currentDetail.max_drawdown * 100).toFixed(2) }}%
              </div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">夏普比率</div>
              <div class="metric-value">{{ currentDetail.sharpe_ratio.toFixed(2) }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">胜率</div>
              <div class="metric-value">{{ (currentDetail.win_rate * 100).toFixed(2) }}%</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="metric-card">
              <div class="metric-label">交易次数</div>
              <div class="metric-value">{{ currentDetail.trades_count }}</div>
            </div>
          </el-col>
        </el-row>

        <!-- 收益曲线图 -->
        <div ref="equityChartRef" class="chart-container"></div>

        <!-- 交易记录 -->
        <h3 style="margin-top: 30px">交易记录</h3>
        <el-table :data="currentDetail.result_detail?.trades || []" stripe max-height="400">
          <el-table-column prop="date" label="日期" width="120" />
          <el-table-column prop="action" label="操作" width="80">
            <template #default="{ row }">
              <el-tag :type="row.action === 'buy' ? 'success' : 'danger'">
                {{ row.action === 'buy' ? '买入' : '卖出' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="price" label="价格" width="100" />
          <el-table-column prop="volume" label="数量" width="100" />
          <el-table-column label="金额" width="120">
            <template #default="{ row }">
              {{ row.cost ? row.cost.toFixed(2) : row.revenue.toFixed(2) }}
            </template>
          </el-table-column>
          <el-table-column label="盈亏" width="120">
            <template #default="{ row }">
              <span v-if="row.profit" :class="row.profit >= 0 ? 'profit' : 'loss'">
                {{ row.profit.toFixed(2) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="reason" label="原因" />
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { backtestAPI, strategyAPI } from '@/utils/api'

const results = ref([])
const strategies = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const detailVisible = ref(false)
const currentDetail = ref(null)
const equityChartRef = ref(null)
const equityChart = ref(null)

const loadResults = async () => {
  loading.value = true
  try {
    const data = await backtestAPI.getResults({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    })
    results.value = data
    total.value = data.length
  } catch (error) {
    ElMessage.error('加载回测结果失败')
  } finally {
    loading.value = false
  }
}

const loadStrategies = async () => {
  try {
    strategies.value = await strategyAPI.getStrategies()
  } catch (error) {
    console.error('加载策略列表失败', error)
  }
}

const getStrategyName = (strategyId) => {
  const strategy = strategies.value.find(s => s.id === strategyId)
  return strategy ? strategy.name : `策略${strategyId}`
}

const viewDetail = async (row) => {
  try {
    const data = await backtestAPI.getResult(row.id)
    currentDetail.value = data
    detailVisible.value = true
    
    // 等待对话框渲染
    setTimeout(() => {
      renderEquityChart()
    }, 100)
  } catch (error) {
    ElMessage.error('加载详情失败')
  }
}

const renderEquityChart = () => {
  if (!equityChartRef.value || !currentDetail.value) return
  
  if (!equityChart.value) {
    equityChart.value = echarts.init(equityChartRef.value)
  }
  
  const dailyValues = currentDetail.value.result_detail?.daily_values || []
  const dates = dailyValues.map(d => d.date)
  const totalValues = dailyValues.map(d => d.total_value)
  
  const option = {
    title: {
      text: '资产曲线',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis'
    },
    xAxis: {
      type: 'category',
      data: dates
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '¥{value}'
      }
    },
    series: [
      {
        name: '总资产',
        type: 'line',
        data: totalValues,
        smooth: true,
        itemStyle: {
          color: '#667eea'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(102, 126, 234, 0.5)' },
              { offset: 1, color: 'rgba(102, 126, 234, 0.1)' }
            ]
          }
        }
      }
    ],
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%'
    }
  }
  
  equityChart.value.setOption(option)
}

watch(detailVisible, (visible) => {
  if (!visible && equityChart.value) {
    equityChart.value.dispose()
    equityChart.value = null
  }
})

onMounted(() => {
  loadResults()
  loadStrategies()
})

onUnmounted(() => {
  if (equityChart.value) {
    equityChart.value.dispose()
  }
})
</script>

<style scoped>
.backtest-result {
  max-width: 1400px;
  margin: 0 auto;
}

.header-card {
  margin-bottom: 20px;
}

.header-card h2 {
  margin: 0;
  color: #303133;
}

.list-card {
  background: white;
}

.profit {
  color: #f56c6c;
  font-weight: bold;
}

.loss {
  color: #67c23a;
  font-weight: bold;
}

.metrics {
  margin-bottom: 20px;
}

.metric-card {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
}

.metric-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.metric-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.chart-container {
  width: 100%;
  height: 400px;
  margin-top: 20px;
}
</style>
