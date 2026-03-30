<template>
  <div class="app">
    <header class="header">
      <h1>AutoStock 智能股价预测系统</h1>
      <p class="subtitle">基于群体智能的多Agent分析预测</p>
    </header>

    <main class="main">
      <div class="search-box">
        <el-input
          v-model="symbol"
          placeholder="输入股票代码 (如: 600519)"
          size="large"
          @keyup.enter="predict"
        >
          <template #append>
            <el-button type="primary" @click="predict" :loading="loading">
              开始预测
            </el-button>
          </template>
        </el-input>
        <div class="options">
          <el-checkbox v-model="useLlm">使用AI分析</el-checkbox>
          <el-select v-model="agentCount" placeholder="Agent数量" size="small">
            <el-option :value="4" label="4个Agent" />
            <el-option :value="8" label="8个Agent" />
            <el-option :value="12" label="12个Agent" />
          </el-select>
          <el-select v-model="debateRounds" placeholder="讨论轮次" size="small">
            <el-option :value="2" label="2轮" />
            <el-option :value="3" label="3轮" />
            <el-option :value="5" label="5轮" />
          </el-select>
        </div>
      </div>

      <div v-if="loading" class="loading">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <p>AI分析师正在讨论中...</p>
      </div>

      <div v-if="result" class="result">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-card class="stock-card">
              <template #header>
                <div class="card-header">
                  <span>{{ result.stock.name }}</span>
                  <el-tag>{{ result.stock.symbol }}</el-tag>
                </div>
              </template>
              <div class="price">
                <span class="current">{{ result.stock.current_price.toFixed(2) }}</span>
              </div>
            </el-card>
          </el-col>

          <el-col :span="16">
            <el-card class="prediction-card">
              <template #header>
                <span>群体预测结果</span>
              </template>
              <div class="prediction-content">
                <div class="main-prediction">
                  <div class="prediction-icon" :class="result.prediction.final_prediction">
                    {{ result.prediction.final_prediction }}
                  </div>
                  <div class="confidence">
                    置信度: {{ (result.prediction.confidence * 100).toFixed(0) }}%
                    <el-tag :type="getConsensusType(result.prediction.consensus_strength)">
                      {{ result.prediction.consensus_strength }}共识
                    </el-tag>
                  </div>
                </div>
                <div class="distribution">
                  <div class="dist-item up">
                    上涨: {{ result.prediction.prediction_distribution.上涨 || 0 }}
                  </div>
                  <div class="dist-item down">
                    下跌: {{ result.prediction.prediction_distribution.下跌 || 0 }}
                  </div>
                  <div class="dist-item neutral">
                    震荡: {{ result.prediction.prediction_distribution.震荡 || 0 }}
                  </div>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-card class="agents-card" style="margin-top: 20px;">
          <template #header>
            <span>分析师团队 (共{{ result.prediction.agents.length }}位)</span>
          </template>
          <el-row :gutter="12">
            <el-col
              v-for="agent in result.prediction.agents"
              :key="agent.name"
              :span="8"
              style="margin-bottom: 12px;"
            >
              <div class="agent-item">
                <div class="agent-header">
                  <span class="agent-name">{{ agent.name }}</span>
                  <el-tag size="small">{{ agent.role }}</el-tag>
                </div>
                <div class="agent-prediction" :class="agent.prediction">
                  {{ agent.prediction }}
                  <span class="confidence">({{ (agent.confidence * 100).toFixed(0) }}%)</span>
                </div>
                <p class="agent-reason">{{ agent.reasoning }}</p>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </div>

      <div v-if="error" class="error">
        <el-alert :title="error" type="error" show-icon />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Loading } from '@element-plus/icons-vue'
import axios from 'axios'

const symbol = ref('')
const loading = ref(false)
const result = ref(null)
const error = ref('')
const useLlm = ref(true)
const agentCount = ref(8)
const debateRounds = ref(3)

const predict = async () => {
  if (!symbol.value) return
  
  loading.value = true
  error.value = ''
  result.value = null

  try {
    const response = await axios.post('/api/predict', {
      symbol: symbol.value,
      use_llm: useLlm.value,
      agent_count: agentCount.value,
      debate_rounds: debateRounds.value
    })

    if (response.data.success) {
      result.value = response.data.data
    } else {
      error.value = response.data.error || '预测失败'
    }
  } catch (e) {
    error.value = e.message || '请求失败'
  } finally {
    loading.value = false
  }
}

const getConsensusType = (strength) => {
  if (strength === '强') return 'success'
  if (strength === '中等') return 'warning'
  return 'info'
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f7fa;
  min-height: 100vh;
}

.app {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  text-align: center;
  padding: 30px 0;
}

.header h1 {
  color: #303133;
  font-size: 28px;
  margin-bottom: 10px;
}

.subtitle {
  color: #909399;
  font-size: 14px;
}

.search-box {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.options {
  display: flex;
  gap: 15px;
  margin-top: 15px;
  align-items: center;
}

.loading {
  text-align: center;
  padding: 60px;
  color: #909399;
}

.loading p {
  margin-top: 15px;
}

.result {
  margin-top: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.price .current {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
}

.prediction-content {
  padding: 10px 0;
}

.main-prediction {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
}

.prediction-icon {
  font-size: 36px;
  font-weight: bold;
  padding: 15px 30px;
  border-radius: 8px;
}

.prediction-icon.上涨 {
  background: #f0f9eb;
  color: #67c23a;
}

.prediction-icon.下跌 {
  background: #fef0f0;
  color: #f56c6c;
}

.prediction-icon.震荡 {
  background: #fdf6ec;
  color: #e6a23c;
}

.confidence {
  font-size: 16px;
  color: #606266;
  display: flex;
  align-items: center;
  gap: 10px;
}

.distribution {
  display: flex;
  gap: 20px;
}

.dist-item {
  padding: 10px 20px;
  border-radius: 4px;
  font-weight: bold;
}

.dist-item.up {
  background: #f0f9eb;
  color: #67c23a;
}

.dist-item.down {
  background: #fef0f0;
  color: #f56c6c;
}

.dist-item.neutral {
  background: #fdf6ec;
  color: #e6a23c;
}

.agent-item {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 6px;
}

.agent-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.agent-name {
  font-weight: bold;
  color: #303133;
}

.agent-prediction {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 8px;
}

.agent-prediction.上涨 {
  color: #67c23a;
}

.agent-prediction.下跌 {
  color: #f56c6c;
}

.agent-prediction.震荡 {
  color: #e6a23c;
}

.agent-reason {
  font-size: 12px;
  color: #909399;
  line-height: 1.5;
}

.error {
  margin-top: 20px;
}
</style>
