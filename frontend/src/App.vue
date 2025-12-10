<template>
  <div id="app">
    <el-container class="app-container">
      <!-- 顶部导航栏 -->
      <el-header class="app-header">
        <div class="header-content">
          <div class="logo">
            <span class="logo-icon">📈</span>
            <span class="logo-text">BitTrade</span>
          </div>
          <el-menu
            :default-active="activeMenu"
            mode="horizontal"
            :ellipsis="false"
            @select="handleMenuSelect"
          >
            <el-menu-item index="/stocks">
              <el-icon><List /></el-icon>
              <span>股票列表</span>
            </el-menu-item>
            <el-menu-item index="/strategy">
              <el-icon><Setting /></el-icon>
              <span>策略配置</span>
            </el-menu-item>
            <el-menu-item index="/backtest">
              <el-icon><TrendCharts /></el-icon>
              <span>回测结果</span>
            </el-menu-item>
            <el-menu-item index="/compare">
              <el-icon><DataLine /></el-icon>
              <span>策略对比</span>
            </el-menu-item>
          </el-menu>
          
          <!-- 主题切换按钮 -->
          <el-button
            :icon="themeStore.isDark ? 'Sunny' : 'Moon'"
            circle
            @click="themeStore.toggleTheme"
            class="theme-toggle"
          >
            <el-icon><component :is="themeStore.isDark ? 'Sunny' : 'Moon'" /></el-icon>
          </el-button>
        </div>
      </el-header>

      <!-- 主内容区 -->
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useThemeStore } from './stores'

const router = useRouter()
const route = useRoute()
const activeMenu = ref(route.path)
const themeStore = useThemeStore()

watch(() => route.path, (newPath) => {
  activeMenu.value = newPath
})

const handleMenuSelect = (index) => {
  router.push(index)
}
</script>

<style>
/* Global styles are now in assets/theme.css */
#app {
  height: 100vh;
  background-color: var(--bg-color);
}

.app-container {
  height: 100%;
}

.app-header {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  padding: 0;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 40px;
  max-width: 1600px;
  margin: 0 auto;
}

.logo {
  display: flex;
  align-items: center;
  margin-right: 60px;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.logo:hover {
  transform: scale(1.05);
}

.logo-icon {
  font-size: 32px;
  margin-right: 12px;
  filter: drop-shadow(0 2px 4px rgba(99, 102, 241, 0.3));
}

.logo-text {
  font-size: 24px;
  font-weight: 800;
  background: linear-gradient(135deg, var(--primary-color), var(--accent-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -0.5px;
}

.el-menu--horizontal {
  border-bottom: none !important;
  background: transparent !important;
  flex-grow: 1;
}

.el-menu--horizontal .el-menu-item {
  font-size: 15px;
  font-weight: 500;
  color: var(--text-secondary);
  border-radius: var(--radius-md);
  margin: 0 4px;
  height: 40px;
  line-height: 40px;
  border-bottom: none !important;
  transition: all 0.3s ease;
}

.el-menu--horizontal .el-menu-item:hover {
  background: rgba(99, 102, 241, 0.1) !important;
  color: var(--primary-color) !important;
}

.el-menu--horizontal .el-menu-item.is-active {
  background: linear-gradient(135deg, var(--primary-color), var(--accent-color)) !important;
  color: white !important;
  box-shadow: 0 4px 6px -1px rgba(99, 102, 241, 0.3);
}

.el-menu--horizontal .el-menu-item .el-icon {
  margin-right: 8px;
  font-size: 18px;
}

.app-main {
  padding: 30px 40px;
  max-width: 1600px;
  margin: 0 auto;
  width: 100%;
}

/* 主题切换按钮 */
.theme-toggle {
  margin-left: auto;
  background: rgba(99, 102, 241, 0.1) !important;
  border: none !important;
  color: var(--primary-color) !important;
  transition: all 0.3s ease;
}

.theme-toggle:hover {
  background: var(--primary-color) !important;
  color: white !important;
  transform: rotate(180deg);
}
</style>
