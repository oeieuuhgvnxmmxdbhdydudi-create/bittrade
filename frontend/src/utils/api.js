import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
    baseURL: '/api',
    timeout: 30000
})

// 请求拦截器
api.interceptors.request.use(
    config => {
        return config
    },
    error => {
        return Promise.reject(error)
    }
)

// 响应拦截器
api.interceptors.response.use(
    response => {
        return response.data
    },
    error => {
        console.error('API Error:', error)
        if (!error.response) {
            ElMessage.error('无法连接到服务器，请检查后端服务是否启动')
        } else if (error.response.status >= 500) {
            ElMessage.error('服务器内部错误')
        }
        return Promise.reject(error)
    }
)

// 数据API
export const dataAPI = {
    // 获取股票列表
    getStocks(params) {
        return api.get('/data/stocks', { params })
    },

    // 获取股票详情
    getStock(tsCode) {
        return api.get(`/data/stocks/${tsCode}`)
    },

    // 获取K线数据
    getKLine(tsCode, startDate, endDate) {
        return api.get(`/data/kline/${tsCode}`, {
            params: { start_date: startDate, end_date: endDate }
        })
    },

    // 更新股票列表
    updateStocks() {
        return api.post('/data/update/stocks')
    },

    // 更新K线数据
    updateKLine(tsCode, startDate, endDate) {
        return api.post('/data/update/kline', {
            ts_code: tsCode,
            start_date: startDate,
            end_date: endDate
        })
    }
}

// 策略API
export const strategyAPI = {
    // 获取策略列表
    getStrategies() {
        return api.get('/strategies')
    },

    // 获取策略类型
    getStrategyTypes() {
        return api.get('/strategies/types')
    },

    // 获取策略详情
    getStrategy(id) {
        return api.get(`/strategies/${id}`)
    },

    // 创建策略
    createStrategy(data) {
        return api.post('/strategies', data)
    },

    // 更新策略
    updateStrategy(id, data) {
        return api.put(`/strategies/${id}`, data)
    },

    // 删除策略
    deleteStrategy(id) {
        return api.delete(`/strategies/${id}`)
    }
}

// 回测API
export const backtestAPI = {
    // 运行回测
    runBacktest(data) {
        return api.post('/backtest/run', data)
    },

    // 获取回测结果列表
    getResults(params) {
        return api.get('/backtest/results', { params })
    },

    // 获取回测结果详情
    getResult(id) {
        return api.get(`/backtest/results/${id}`)
    }
}

export default api
