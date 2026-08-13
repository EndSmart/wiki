export interface ResponseBase {
  code: number
  message: string
  data?: any
}

export interface PageData {
  total: number
  items: any[]
  page: number
  page_size: number
}

// ============== User ==============
export interface UserBase {
  username: string
  email?: string
}

export interface UserCreate extends UserBase {
  password: string
}

export interface UserResponse extends UserBase {
  id: number
  status: string
  created_at: string
}

// ============== Session ==============
export interface SessionBase {
  title: string
  description?: string
}

export interface SessionCreate extends SessionBase {}

export interface SessionUpdate {
  title?: string
  description?: string
  status?: string
}

export interface SessionResponse extends SessionBase {
  id: number
  user_id: number
  source_type: string
  status: string
  created_at: string
  updated_at: string
  document_count: number
}

// ============== Block ==============
export interface BlockBase {
  block_type: string
  content: string
  meta_info?: Record<string, any>
  sort_order: number
}

export interface BlockCreate extends BlockBase {}

export interface BlockResponse extends BlockBase {
  id: number
  document_id: number
  created_at: string
}

// ============== Document ==============
export interface DocumentBase {
  title: string
  content?: string
  content_type?: string
  parent_id?: number | null
  level?: number
  sort_order?: number
  status?: string
}

export interface DocumentCreate extends DocumentBase {
  session_id: number
  blocks?: BlockCreate[]
}

export interface DocumentUpdate {
  title?: string
  content?: string
  content_type?: string
  parent_id?: number | null
  level?: number
  sort_order?: number
  status?: string
}

export interface DocumentResponse extends DocumentBase {
  id: number
  session_id: number
  user_id: number
  is_assembled: boolean
  assembled_from?: number[]
  word_count: number
  status: string
  created_at: string
  updated_at: string
  blocks: BlockResponse[]
  tags: any[]
  children_count: number
}

export interface DocumentAssemble {
  document_ids: number[]
  title: string
  description?: string
}

export interface DocumentExport {
  format: string
}

// ============== Tag ==============
export interface TagBase {
  name: string
  color?: string
}

export interface TagCreate extends TagBase {}

export interface TagResponse extends TagBase {
  id: number
  user_id: number
  created_at: string
}

// ============== TTS ==============
export interface TTSRequest {
  text: string
  voice?: string
  rate?: string
}

export interface TTSVoice {
  name: string
  display_name: string
  locale: string
  gender: string
}

// ============== Search ==============
export interface SearchResult {
  id: number
  title: string
  content: string
  type: string
  score: number
  highlight?: string
}

export interface SearchResponse {
  query: string
  total: number
  results: SearchResult[]
}
