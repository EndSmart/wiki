import api from './client'

export interface GraphNode {
  id: string
  name: string
  type: string
  category: number
  value: number
  symbolSize: number
  itemStyle?: { color: string }
  data: any
}

export interface GraphLink {
  source: string
  target: string
  relation: string
  value: number
}

export interface GraphData {
  code: number
  data: {
    nodes: GraphNode[]
    links: GraphLink[]
    categories: { name: string }[]
  }
}

export const graphApi = {
  getGraph: () => api.get('/graph') as Promise<GraphData>,
}
