import React, { useEffect, useState } from 'react'
import { Download, Film, Play, Plus, Search, Trash2 } from 'lucide-react'
import { api } from '../api'
import { STYLE_EMOJIS, STYLE_GRADIENTS } from '../data/constants'
import VideoPlayerModal from '../components/VideoPlayerModal'

export default function LibraryPage({ onCreateNew, onCountChange }) {
  const [videos, setVideos] = useState([])
  const [statusFilter, setStatusFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selected, setSelected] = useState(null)

  const loadVideos = async () => {
    try {
      setError('')
      const data = await api.listVideos(statusFilter, search)
      setVideos(data)
      if (statusFilter === 'all' && !search.trim()) {
        onCountChange?.(data.length)
      }
    } catch (err) {
      setError('Could not load videos. Make sure the FastAPI backend is running on http://localhost:8000.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadVideos()
    const timer = setInterval(loadVideos, 5000)
    return () => clearInterval(timer)
  }, [statusFilter, search])

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this cartoon video permanently?')) return
    try {
      await api.deleteVideo(id)
      loadVideos()
    } catch (err) {
      setError(err.message || 'Delete failed.')
    }
  }

  const completedCount = videos.filter((v) => v.status === 'completed').length

  return (
    <div className="container studio-page">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'end', gap: 16 }}>
        <div>
          <span className="pill"><Film size={14} /> Video Library Dashboard</span>
          <h1 style={{ fontSize: 'clamp(1.9rem, 3.2vw, 2.6rem)', marginTop: 10 }}>
            Your Cartoon Creations
          </h1>
          <p style={{ color: 'var(--text-muted)' }}>
            {videos.length} total project{videos.length === 1 ? '' : 's'} · {completedCount} completed MP4 video{completedCount === 1 ? '' : 's'}.
          </p>
        </div>
        <button className="btn-primary" onClick={onCreateNew}>
          <Plus size={18} /> New Cartoon Video
        </button>
      </div>

      <div className="library-toolbar">
        <div style={{ position: 'relative', flex: '1 1 260px', maxWidth: 420 }}>
          <Search size={16} style={{ position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
          <input
            className="input"
            style={{ paddingLeft: 40 }}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search stories, titles, or morals..."
          />
        </div>
        <div className="chip-group">
          {['all', 'completed', 'generating', 'failed'].map((st) => (
            <button
              key={st}
              className={`toggle-chip ${statusFilter === st ? 'active' : ''}`}
              onClick={() => setStatusFilter(st)}
              style={{ textTransform: 'capitalize' }}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="error-banner" style={{ marginBottom: 18 }}>{error}</div>}

      {loading ? (
        <div className="panel" style={{ textAlign: 'center', padding: 50, color: 'var(--text-muted)' }}>
          Loading your video library...
        </div>
      ) : videos.length === 0 ? (
        <div className="panel" style={{ textAlign: 'center', padding: '60px 24px' }}>
          <div style={{ fontSize: '3rem', marginBottom: 10 }}>🎬</div>
          <h2 style={{ marginBottom: 8 }}>No Cartoon Videos Yet</h2>
          <p style={{ color: 'var(--text-muted)', marginBottom: 20 }}>
            Turn your first story idea into an animated video with narration and subtitles!
          </p>
          <button className="btn-primary" onClick={onCreateNew}>
            <Plus size={18} /> Create Your First Video
          </button>
        </div>
      ) : (
        <div className="library-grid">
          {videos.map((v) => (
            <div key={v.id} className="video-card">
              <div
                className="video-thumb"
                style={{ background: STYLE_GRADIENTS[v.style] || 'var(--bg-elevated)' }}
              >
                {v.thumbnail_url ? (
                  <img src={api.mediaUrl(v.thumbnail_url)} alt={v.title} />
                ) : (
                  <span style={{ fontSize: '3.2rem' }}>{STYLE_EMOJIS[v.style] || '🎬'}</span>
                )}
                <span className={`status-badge status-${v.status}`}>
                  {v.status === 'generating' ? `${v.progress}%` : v.status}
                </span>
              </div>
              <div className="video-card-body">
                <h3 style={{ fontSize: '1.05rem', lineHeight: 1.3 }}>{v.title}</h3>
                <div className="video-meta-row">
                  <span className="meta-tag">{v.style_name}</span>
                  <span className="meta-tag">{v.language_name}</span>
                  <span className="meta-tag">{v.duration}s · {v.aspect_ratio}</span>
                </div>
                {v.status === 'generating' && (
                  <div className="progress-bar-track" style={{ margin: '4px 0' }}>
                    <div className="progress-bar-fill" style={{ width: `${v.progress}%` }} />
                  </div>
                )}
                {v.moral && (
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                    {v.moral}
                  </p>
                )}
                <div className="video-card-actions">
                  <button
                    className="btn-primary"
                    style={{ flex: 1, padding: '9px 12px', fontSize: '0.84rem', borderRadius: 12 }}
                    onClick={() => setSelected(v)}
                  >
                    <Play size={14} /> {v.status === 'completed' ? 'Play' : 'Details'}
                  </button>
                  {v.status === 'completed' && v.video_url && (
                    <a
                      className="btn-secondary"
                      style={{ padding: '9px 12px', borderRadius: 12 }}
                      href={api.downloadUrl(v.id)}
                      download
                      title="Download MP4"
                    >
                      <Download size={15} />
                    </a>
                  )}
                  <button
                    className="btn-danger"
                    style={{ padding: '9px 12px' }}
                    onClick={() => handleDelete(v.id)}
                    title="Delete video"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <VideoPlayerModal
        project={selected}
        onClose={() => setSelected(null)}
        onDelete={handleDelete}
      />
    </div>
  )
}
