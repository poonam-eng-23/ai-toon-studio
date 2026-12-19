import React from 'react'
import { Download, Heart, Trash2, Users, X } from 'lucide-react'
import { api } from '../api'

export default function VideoPlayerModal({ project, onClose, onDelete }) {
  if (!project) return null

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', gap: 12 }}>
          <div>
            <span className="pill" style={{ marginBottom: 8 }}>
              {project.style_name} · {project.language_name} · {project.aspect_ratio} · {project.duration}s
            </span>
            <h2 style={{ fontSize: '1.5rem' }}>{project.title}</h2>
          </div>
          <button
            className="btn-secondary"
            style={{ padding: 8, borderRadius: 12 }}
            onClick={onClose}
            aria-label="Close modal"
          >
            <X size={18} />
          </button>
        </div>

        {project.video_url && (
          <video
            className="video-player"
            controls
            autoPlay
            src={api.mediaUrl(project.video_url)}
          />
        )}

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 14 }}>
          {project.video_url && (
            <a className="btn-primary" href={api.downloadUrl(project.id)} download>
              <Download size={17} /> Download MP4
            </a>
          )}
          <button
            className="btn-danger"
            onClick={() => {
              onDelete(project.id)
              onClose()
            }}
          >
            <Trash2 size={15} /> Delete Video
          </button>
        </div>

        {project.moral && (
          <div className="moral-box">
            <strong style={{ display: 'inline-flex', alignItems: 'center', gap: 6, color: '#fde047' }}>
              <Heart size={15} /> Moral of the Story:
            </strong>{' '}
            {project.moral}
          </div>
        )}

        {project.characters?.length > 0 && (
          <div style={{ marginTop: 16 }}>
            <h3 style={{ fontSize: '1.05rem', marginBottom: 8, display: 'flex', alignItems: 'center', gap: 7 }}>
              <Users size={16} color="#c4b5fd" /> Character Consistency Bible
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 10 }}>
              {project.characters.map((ch, idx) => (
                <div key={idx} className="scene-card" style={{ marginBottom: 0 }}>
                  <div style={{ fontWeight: 700, color: '#f9a8d4' }}>
                    {ch.name} <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>({ch.role})</span>
                  </div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: 4 }}>
                    {ch.visual_description}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {project.scenes?.length > 0 && (
          <div style={{ marginTop: 18 }}>
            <h3 style={{ fontSize: '1.05rem', marginBottom: 8 }}>Scene-by-Scene Script</h3>
            {project.scenes.map((sc, idx) => (
              <div key={idx} className="scene-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 700, fontSize: '0.9rem' }}>
                  <span>Scene {sc.scene_number}: {sc.title}</span>
                  <span style={{ color: '#93c5fd', fontSize: '0.78rem' }}>{sc.duration_seconds}s · {sc.camera_motion}</span>
                </div>
                <p style={{ fontSize: '0.88rem', marginTop: 4 }}>{sc.narration}</p>
                {sc.dialogue && (
                  <p style={{ fontSize: '0.84rem', color: '#f9a8d4', marginTop: 3 }}>
                    “{sc.dialogue}”
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        <div style={{ marginTop: 12, fontSize: '0.76rem', color: 'var(--text-muted)' }}>
          Providers used: Story <strong>{project.story_provider}</strong> · Visuals <strong>{project.image_provider}</strong> · Voice <strong>{project.tts_provider}</strong>
        </div>
      </div>
    </div>
  )
}
