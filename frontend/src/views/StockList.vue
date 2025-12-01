<template>
  <div class="stock-list fade-in">
    <div class="page-header">
      <div class="header-left">
        <h2 class="page-title">A股股票列表</h2>
        <p class="page-subtitle">管理和分析您的股票池，支持实时行情更新与策略回测</p>
      </div>
      <div class="header-right">
        <el-input
          v-model="searchText"
          placeholder="搜索股票代码或名称..."
          class="search-input"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="handleUpdateStocks" :loading="updating" class="action-btn">
          <el-icon><Refresh /></el-icon>
          同步最新数据
        </el-button>
      </div>
    </div>

    <div class="modern-card table-container">
      <el-table
        v-if="stocks.length > 0"
        :data="stocks"
        style="width: 100%"
        v-loading="loading"
        :header-cell-style="{ background: '#f8fafc', color: '#64748b' }"
        @row-click="handleRowClick"
        :row-style="{ cursor: 'pointer' }"
      >
        <el-table-column prop="ts_code" label="代码" width="120">
          <template #default="{ row }">
            <el-tag size="small" effect="plain" class="code-tag">{{ row.ts_code }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="名称" width="150">
          <template #default="{ row }">
            <span class="stock-name">{{ row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="industry" label="行业" width="120" />
        <el-table-column prop="area" label="地域" width="100" />
        <el-table-column prop="market" label="市场" width="100">
          <template #default="{ row }">
            <el-tag :type="getMarketTagType(row.market)" size="small">{{ row.market }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="list_date" label="上市日期" width="120" />
        <el-table-column label="操作" min-width="200" align="right">
          <template #default="{ row }">
            <el-button size="small" plain @click.stop="viewKLine(row)">
              <el-icon><TrendCharts /></el-icon> K线
            </el-button>
            <el-button size="small" type="primary" @click.stop="runBacktest(row)">
              <el-icon><VideoPlay /></el-icon> 回测
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-else class="empty-state">
        <div class="empty-icon-wrapper">
          <el-icon class="empty-icon"><DataLine /></el-icon>
        </div>
        <h3>暂无股票数据</h3>
        <p>您可以从数据源同步最新数据，或者使用演示数据快速体验</p>
        <div class="empty-actions">
          <el-button type="primary" size="large" @click="handleUpdateStocks" :loading="updating">
            <el-icon><Refresh /></el-icon>
            同步数据
          </el-button>
          <el-button size="large" @click="loadDemoData">
            <el-icon><MagicStick /></el-icon>
            加载演示数据
          </el-button>
        </div>
      </div>

      <div class="pagination-wrapper" v-if="stocks.length > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[20, 50, 100, 200]"
          layout="total, sizes, prev, pager, next, jumper"
          background
        />
      </div>
    </div>

    <!-- 回测对话框 -->
    <el-dialog v-model="backtestDialogVisible" title="配置回测" width="500px" class="custom-dialog">
      <el-form :model="backtestForm" label-width="100px">
        <el-form-item label="股票">
          <el-input v-model="backtestForm.stockName" disabled />
        </el-form-item>
        <el-form-item label="策略">
          <el-select v-model="backtestForm.strategyId" placeholder="请选择策略" style="width: 100%">
            <el-option
              v-for="strategy in strategies"
              :key="strategy.id"
              :label="strategy.name"
              :value="strategy.id"
            />
            <template #empty>
              <div style="padding: 20px; text-align: center;">
                <p style="color: #909399; margin-bottom: 12px;">暂无可用策略</p>
                <el-button type="primary" size="small" @click="goToStrategyConfig">
                  <el-icon><Plus /></el-icon>
                  去创建策略
                </el-button>
              </div>
            </template>
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker
            v-model="backtestForm.startDate"
            type="date"
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker
            v-model="backtestForm.endDate"
            type="date"
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="初始资金">
          <el-input-number v-model="backtestForm.initialCapital" :min="10000" :step="10000" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="backtestDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRunBacktest" :loading="backtesting">
          开始回测
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { dataAPI, strategyAPI, backtestAPI } from '@/utils/api'

const router = useRouter()

const stocks = ref([])
const total = ref(0)
const strategies = ref([])
const loading = ref(false)
const updating = ref(false)
const searchText = ref('')
const currentPage = ref(1)
const pageSize = ref(20)

const backtestDialogVisible = ref(false)
const backtesting = ref(false)
const backtestForm = ref({
  stockCode: '',
  stockName: '',
  strategyId: null,
  startDate: '',
  endDate: '',
  initialCapital: 100000
})

const getMarketTagType = (market) => {
  const map = {
    '主板': '',
    '创业板': 'warning',
    '科创板': 'danger',
    '北交所': 'success'
  }
  return map[market] || 'info'
}

const loadStocks = async () => {
  loading.value = true
  try {
    const skip = (currentPage.value - 1) * pageSize.value
    const data = await dataAPI.getStocks({ 
      skip, 
      limit: pageSize.value,
      search: searchText.value 
    })
    stocks.value = data.items
    total.value = data.total
  } catch (error) {
    // Silent error for initial load
    console.error(error)
  } finally {
    loading.value = false
  }
}

// Watch for page or search changes
import { watch } from 'vue'
watch([currentPage, pageSize], () => {
  loadStocks()
})

let searchTimer = null
watch(searchText, () => {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    currentPage.value = 1
    loadStocks()
  }, 300)
})

const loadDemoData = () => {
  loading.value = true
  setTimeout(() => {
    stocks.value = [
      { ts_code: '000001.SZ', name: '平安银行', industry: '银行', area: '深圳', market: '主板', list_date: '19910403' },
      { ts_code: '600519.SH', name: '贵州茅台', industry: '白酒', area: '贵州', market: '主板', list_date: '20010827' },
      { ts_code: '300750.SZ', name: '宁德时代', industry: '电气设备', area: '福建', market: '创业板', list_date: '20180611' },
      { ts_code: '601318.SH', name: '中国平安', industry: '保险', area: '深圳', market: '主板', list_date: '20070301' },
      { ts_code: '002594.SZ', name: '比亚迪', industry: '汽车整车', area: '深圳', market: '主板', list_date: '20110630' },
    ]
    total.value = 5
    loading.value = false
    ElMessage.success('演示数据加载成功')
  }, 800)
}

const loadStrategies = async () => {
  try {
    strategies.value = await strategyAPI.getStrategies()
  } catch (error) {
    console.error('加载策略列表失败', error)
  }
}

const handleUpdateStocks = async () => {
  updating.value = true
  try {
    const result = await dataAPI.updateStocks()
    ElMessage.success(result.message)
    await loadStocks()
  } catch (error) {
    ElMessage.error('更新股票列表失败')
  } finally {
    updating.value = false
  }
}

const handleRowClick = (row) => {
  viewKLine(row)
}

const viewKLine = (row) => {
  router.push(`/kline/${row.ts_code}`)
}

const runBacktest = (row) => {
  backtestForm.value.stockCode = row.ts_code
  backtestForm.value.stockName = `${row.name} (${row.ts_code})`
  
  const endDate = new Date()
  const startDate = new Date()
  startDate.setFullYear(startDate.getFullYear() - 1)
  
  backtestForm.value.startDate = startDate.toISOString().split('T')[0]
  backtestForm.value.endDate = endDate.toISOString().split('T')[0]
  
  backtestDialogVisible.value = true
}

const handleRunBacktest = async () => {
  if (!backtestForm.value.strategyId) {
    ElMessage.warning('请选择策略')
    return
  }
  
  backtesting.value = true
  try {
    const result = await backtestAPI.runBacktest({
      strategy_id: backtestForm.value.strategyId,
      stock_code: backtestForm.value.stockCode,
      start_date: backtestForm.value.startDate,
      end_date: backtestForm.value.endDate,
      initial_capital: backtestForm.value.initialCapital
    })
    
    ElMessage.success('回测完成')
    backtestDialogVisible.value = false
    router.push('/backtest')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '回测失败')
  } finally {
    backtesting.value = false
  }
}

const goToStrategyConfig = () => {
  backtestDialogVisible.value = false
  router.push('/strategy')
}

onMounted(() => {
  loadStocks()
  loadStrategies()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.page-subtitle {
  color: var(--text-secondary);
  font-size: 14px;
}

.header-right {
  display: flex;
  gap: 16px;
  align-items: center;
}

.search-input {
  width: 300px;
}

.table-container {
  padding: 20px;
  min-height: 600px;
  display: flex;
  flex-direction: column;
}

.code-tag {
  font-family: 'Roboto Mono', monospace;
  font-weight: 500;
}

.stock-name {
  font-weight: 600;
  color: var(--text-primary);
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 60px 0;
  text-align: center;
}

.empty-icon-wrapper {
  width: 80px;
  height: 80px;
  background: #f1f5f9;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24px;
}

.empty-icon {
  font-size: 40px;
  color: #94a3b8;
}

.empty-state h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.empty-state p {
  color: var(--text-secondary);
  margin-bottom: 32px;
  max-width: 400px;
  line-height: 1.6;
}

.empty-actions {
  display: flex;
  gap: 16px;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
