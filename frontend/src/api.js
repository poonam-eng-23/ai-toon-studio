const API_BASE = import.meta.env.VITE_API_URL || ''

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text()
    let message = text || `Request failed (${res.status})`
    try {
      const parsed = JSON.parse(text)
      message = parsed.detail || message
    } catch {
      // keep raw text
    }
    throw new Error(message)
  }
  return res.json()
}

export const api = {
  health: () => request('/api/health'),
  meta: () => request('/api/meta'),
  generateStory: (payload) =>
    request('/api/stories/generate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  createVideo: (payload) =>
    request('/api/videos', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  listVideos: (status = 'all', search = '') => {
    const params = new URLSearchParams()
    if (status && status !== 'all') params.set('status', status)
    if (search.trim()) params.set('search', search.trim())
    const qs = params.toString()
    return request(`/api/videos${qs ? `?${qs}` : ''}`)
  },
  getVideo: (id) => request(`/api/videos/${id}`),
  deleteVideo: (id) => request(`/api/videos/${id}`, { method: 'DELETE' }),
  downloadUrl: (id) => `${API_BASE}/api/videos/${id}/download`,
  mediaUrl: (path) => (path ? `${API_BASE}${path}` : ''),
}
