<template>
  <div class="strategy-config">
    <el-row :gutter="20">
      <!-- 策略列表 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>策略列表</span>
              <el-button type="primary" size="small" @click="showCreateDialog">
                <el-icon><Plus /></el-icon>
                新建策略
              </el-button>
            </div>
          </template>

          <el-table :data="strategies" v-loading="loading" stripe>
            <el-table-column prop="name" label="策略名称" />
            <el-table-column prop="type" label="类型" width="120" />
            <el-table-column label="操作" width="180">
              <template #default="{ row }">
                <el-button size="small" @click="viewStrategy(row)">
                  查看
                </el-button>
                <el-button size="small" type="danger" @click="deleteStrategy(row)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 策略类型 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>可用策略类型</span>
          </template>

          <div v-for="type in strategyTypes" :key="type.type" class="strategy-type">
            <h3>{{ type.name }}</h3>
            <p>类型: {{ type.type }}</p>
            <div class="params">
              <div v-for="(param, key) in type.params_schema" :key="key" class="param-item">
                <strong>{{ param.label }}:</strong>
                <span>默认值 {{ param.default }}, 范围 [{{ param.min }}, {{ param.max }}]</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 创建/编辑策略对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑策略' : '创建策略'"
      width="600px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="策略名称">
          <el-input v-model="form.name" placeholder="请输入策略名称" />
        </el-form-item>
        
        <el-form-item label="策略类型">
          <el-select
            v-model="form.type"
            placeholder="请选择策略类型"
            @change="handleTypeChange"
            :disabled="isEdit"
          >
            <el-option
              v-for="type in strategyTypes"
              :key="type.type"
              :label="type.name"
              :value="type.type"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="策略描述">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入策略描述"
          />
        </el-form-item>

        <!-- 动态参数 -->
        <div v-if="currentParamsSchema">
          <h4 style="margin: 20px 0 10px 0">策略参数</h4>
          <el-form-item
            v-for="(param, key) in currentParamsSchema"
            :key="key"
            :label="param.label"
          >
            <el-input-number
              v-model="form.params[key]"
              :min="param.min"
              :max="param.max"
              :step="param.type === 'float' ? 0.1 : 1"
              :precision="param.type === 'float' ? 2 : 0"
            />
          </el-form-item>
        </div>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ isEdit ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { strategyAPI } from '@/utils/api'

const strategies = ref([])
const strategyTypes = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const submitting = ref(false)
const isEdit = ref(false)

const form = ref({
  id: null,
  name: '',
  type: '',
  description: '',
  params: {}
})

const currentParamsSchema = computed(() => {
  if (!form.value.type) return null
  const type = strategyTypes.value.find(t => t.type === form.value.type)
  return type?.params_schema || null
})

const loadStrategies = async () => {
  loading.value = true
  try {
    strategies.value = await strategyAPI.getStrategies()
  } catch (error) {
    ElMessage.error('加载策略列表失败')
  } finally {
    loading.value = false
  }
}

const loadStrategyTypes = async () => {
  try {
    strategyTypes.value = await strategyAPI.getStrategyTypes()
  } catch (error) {
    ElMessage.error('加载策略类型失败')
  }
}

const showCreateDialog = () => {
  isEdit.value = false
  form.value = {
    id: null,
    name: '',
    type: '',
    description: '',
    params: {}
  }
  dialogVisible.value = true
}

const viewStrategy = (row) => {
  isEdit.value = true
  form.value = {
    id: row.id,
    name: row.name,
    type: row.type,
    description: row.description,
    params: row.params
  }
  dialogVisible.value = true
}

const handleTypeChange = () => {
  // 重置参数为默认值
  if (currentParamsSchema.value) {
    const params = {}
    for (const [key, param] of Object.entries(currentParamsSchema.value)) {
      params[key] = param.default
    }
    form.value.params = params
  }
}

const handleSubmit = async () => {
  if (!form.value.name) {
    ElMessage.warning('请输入策略名称')
    return
  }
  if (!form.value.type) {
    ElMessage.warning('请选择策略类型')
    return
  }

  submitting.value = true
  try {
    if (isEdit.value) {
      await strategyAPI.updateStrategy(form.value.id, {
        name: form.value.name,
        description: form.value.description,
        params: form.value.params
      })
      ElMessage.success('策略更新成功')
    } else {
      await strategyAPI.createStrategy({
        name: form.value.name,
        type: form.value.type,
        description: form.value.description,
        params: form.value.params
      })
      ElMessage.success('策略创建成功')
    }
    
    dialogVisible.value = false
    await loadStrategies()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

const deleteStrategy = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除策略 "${row.name}" 吗？`, '确认删除', {
      type: 'warning'
    })
    
    await strategyAPI.deleteStrategy(row.id)
    ElMessage.success('策略已删除')
    await loadStrategies()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadStrategies()
  loadStrategyTypes()
})
</script>

<style scoped>
.strategy-config {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.strategy-type {
  padding: 15px;
  margin-bottom: 15px;
  background: #f5f7fa;
  border-radius: 4px;
}

.strategy-type h3 {
  margin: 0 0 10px 0;
  color: #303133;
}

.strategy-type p {
  margin: 5px 0;
  color: #606266;
}

.params {
  margin-top: 10px;
}

.param-item {
  margin: 5px 0;
  font-size: 14px;
  color: #606266;
}

.param-item strong {
  color: #303133;
  margin-right: 5px;
}
</style>
