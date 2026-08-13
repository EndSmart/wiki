<template>
  <div class="graph-page">
    <header class="page-header">
      <h2>知识图谱</h2>
      <p class="subtitle">可视化文档、标签之间的关系</p>
    </header>

    <div class="graph-controls">
      <div class="legend">
        <div class="legend-item">
          <span class="legend-dot document"></span>
          <span>文档</span>
        </div>
        <div class="legend-item">
          <span class="legend-dot tag"></span>
          <span>标签</span>
        </div>
      </div>
      <button class="btn-refresh" @click="loadGraph" :disabled="loading">
        🔄 {{ loading ? '加载中...' : '刷新' }}
      </button>
    </div>

    <div class="graph-container" ref="chartContainer"></div>

    <div class="graph-stats" v-if="graphData">
      <span>节点: {{ graphData.nodes.length }}</span>
      <span>关系: {{ graphData.links.length }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { graphApi } from '../api/graph'
import type { GraphNode, GraphLink } from '../api/graph'

const chartContainer = ref<HTMLDivElement | null>(null)
const loading = ref(false)
const graphData = ref<{ nodes: GraphNode[]; links: GraphLink[]; categories: { name: string }[] } | null>(null)

// 按需加载 echarts，避免增大主包体积
let echartsLib: any = null
let chart: any = null

async function getEcharts() {
  if (!echartsLib) {
    echartsLib = await import('echarts')
  }
  return echartsLib
}

async function loadGraph() {
  loading.value = true
  try {
    const res = await graphApi.getGraph()
    if (res.code === 200) {
      graphData.value = res.data
      await renderChart(res.data)
    }
  } finally {
    loading.value = false
  }
}

async function renderChart(data: { nodes: GraphNode[]; links: GraphLink[]; categories: { name: string }[] }) {
  if (!chartContainer.value) return
  
  const echarts = await getEcharts()
  
  if (!chart) {
    chart = echarts.init(chartContainer.value)
    
    chart.on('click', (params: any) => {
      if (params.dataType === 'node' && params.data.type === 'document') {
        const docId = params.data.data.id
        window.open(`/documents/${docId}`, '_blank')
      }
    })
  }
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        if (params.dataType === 'node') {
          return `<strong>${params.data.name}</strong><br/>类型: ${params.data.type === 'document' ? '文档' : '标签'}`
        }
        return `${params.data.source} → ${params.data.target}<br/>关系: ${params.data.relation}`
      }
    },
    legend: {
      show: false,
    },
    series: [
      {
        type: 'graph',
        layout: 'force',
        data: data.nodes as any,
        links: data.links as any,
        categories: data.categories as any,
        roam: true,
        draggable: true,
        label: {
          show: true,
          position: 'right',
          formatter: '{b}',
          fontSize: 12,
        },
        force: {
          repulsion: 300,
          gravity: 0.1,
          edgeLength: [50, 200],
        },
        emphasis: {
          focus: 'adjacency',
          lineStyle: {
            width: 4,
          }
        },
        lineStyle: {
          color: 'source',
          curveness: 0.1,
          width: 1.5,
        },
        itemStyle: {
          borderColor: '#fff',
          borderWidth: 2,
          shadowBlur: 10,
          shadowColor: 'rgba(0, 0, 0, 0.1)',
        },
        zoom: 0.8,
      }
    ]
  }
  
  chart.setOption(option)
}

function handleResize() {
  chart?.resize()
}

onMounted(() => {
  loadGraph()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
  chart = null
})
</script>

<style scoped>
.graph-page {
  height: calc(100vh - 60px);
  display: flex;
  flex-direction: column;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 28px;
  color: #1a1a2e;
}

.subtitle {
  color: #666;
  margin-top: 6px;
}

.graph-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.legend {
  display: flex;
  gap: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #666;
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.legend-dot.document {
  background: #5470c6;
}

.legend-dot.tag {
  background: #91cc75;
}

.btn-refresh {
  padding: 8px 16px;
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.btn-refresh:hover {
  border-color: #e94560;
  color: #e94560;
}

.btn-refresh:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.graph-container {
  flex: 1;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.graph-stats {
  display: flex;
  gap: 20px;
  margin-top: 16px;
  color: #666;
  font-size: 14px;
}
</style>
