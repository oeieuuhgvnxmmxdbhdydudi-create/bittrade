import { createRouter, createWebHistory } from 'vue-router'

const routes = [
    {
        path: '/',
        redirect: '/stocks'
    },
    {
        path: '/stocks',
        name: 'StockList',
        component: () => import('@/views/StockList.vue')
    },
    {
        path: '/kline/:code',
        name: 'KLineChart',
        component: () => import('@/views/KLineChart.vue')
    },
    {
        path: '/strategy',
        name: 'StrategyConfig',
        component: () => import('@/views/StrategyConfig.vue')
    },
    {
        path: '/backtest',
        name: 'BacktestResult',
        component: () => import('@/views/BacktestResult.vue')
    },
    {
        path: '/compare',
        name: 'StrategyCompare',
        component: () => import('@/views/StrategyCompare.vue')
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

export default router
