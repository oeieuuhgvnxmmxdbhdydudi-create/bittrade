/**
 * 全局状态管理
 * 使用Pinia管理应用状态
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

// 主题Store
export const useThemeStore = defineStore('theme', () => {
    const isDark = ref(false)

    // 切换主题
    const toggleTheme = () => {
        isDark.value = !isDark.value
        applyTheme()
    }

    // 设置主题
    const setTheme = (dark) => {
        isDark.value = dark
        applyTheme()
    }

    // 应用主题
    const applyTheme = () => {
        if (isDark.value) {
            document.documentElement.classList.add('dark')
            localStorage.setItem('theme', 'dark')
        } else {
            document.documentElement.classList.remove('dark')
            localStorage.setItem('theme', 'light')
        }
    }

    // 初始化主题
    const initTheme = () => {
        const savedTheme = localStorage.getItem('theme')
        if (savedTheme === 'dark') {
            isDark.value = true
            applyTheme()
        }
    }

    return {
        isDark,
        toggleTheme,
        setTheme,
        initTheme
    }
})

// 用户配置Store
export const useConfigStore = defineStore('config', () => {
    const initialCapital = ref(100000)
    const commission = ref(0.0003)
    const slippage = ref(0.001)

    // 保存配置
    const saveConfig = () => {
        localStorage.setItem('userConfig', JSON.stringify({
            initialCapital: initialCapital.value,
            commission: commission.value,
            slippage: slippage.value
        }))
    }

    // 加载配置
    const loadConfig = () => {
        const saved = localStorage.getItem('userConfig')
        if (saved) {
            const config = JSON.parse(saved)
            initialCapital.value = config.initialCapital || 100000
            commission.value = config.commission || 0.0003
            slippage.value = config.slippage || 0.001
        }
    }

    return {
        initialCapital,
        commission,
        slippage,
        saveConfig,
        loadConfig
    }
})

// WebSocket连接Store
export const useWebSocketStore = defineStore('websocket', () => {
    const isConnected = ref(false)
    const realtimeData = ref(null)
    const ws = ref(null)

    // 连接WebSocket
    const connect = (stockCode) => {
        if (ws.value) {
            ws.value.close()
        }

        ws.value = new WebSocket(`ws://localhost:8000/ws/realtime/${stockCode}`)

        ws.value.onopen = () => {
            isConnected.value = true
            console.log('WebSocket连接成功')
        }

        ws.value.onmessage = (event) => {
            realtimeData.value = JSON.parse(event.data)
        }

        ws.value.onerror = (error) => {
            console.error('WebSocket错误:', error)
            isConnected.value = false
        }

        ws.value.onclose = () => {
            isConnected.value = false
            console.log('WebSocket连接关闭')
        }
    }

    // 断开连接
    const disconnect = () => {
        if (ws.value) {
            ws.value.close()
            ws.value = null
            isConnected.value = false
        }
    }

    return {
        isConnected,
        realtimeData,
        connect,
        disconnect
    }
})

// 回测结果Store
export const useBacktestStore = defineStore('backtest', () => {
    const results = ref([])
    const currentResult = ref(null)
    const isLoading = ref(false)

    // 设置回测结果列表
    const setResults = (data) => {
        results.value = data
    }

    // 设置当前查看的结果
    const setCurrentResult = (data) => {
        currentResult.value = data
    }

    // 添加新结果
    const addResult = (data) => {
        results.value.unshift(data)
    }

    return {
        results,
        currentResult,
        isLoading,
        setResults,
        setCurrentResult,
        addResult
    }
})
