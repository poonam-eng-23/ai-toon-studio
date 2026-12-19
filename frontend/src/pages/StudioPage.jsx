import React, { useEffect, useState } from 'react'
import {
  BookOpen,
  CheckCircle2,
  Download,
  Film,
  Heart,
  Loader2,
  Music,
  RefreshCw,
  Sparkles,
  Subtitles,
  Users,
  Wand2,
} from 'lucide-react'
import { api } from '../api'
import {
  EXAMPLE_PROMPTS,
  FALLBACK_DURATIONS,
  FALLBACK_LANGUAGES,
  FALLBACK_MOODS,
  FALLBACK_RATIOS,
  FALLBACK_STYLES,
  STYLE_EMOJIS,
} from '../data/constants'

export default function StudioPage({
  prompt,
  setPrompt,
  style,
  setStyle,
  musicMood,
  setMusicMood,
  onVideoCreated,
  onGoLibrary,
}) {
  const [duration, setDuration] = useState(15)
  const [aspectRatio, setAspectRatio] = useState('16:9')
  const [language, setLanguage] = useState('en')
  const [category, setCategory] = useState('Kids Moral Story')
  const [includeSubtitles, setIncludeSubtitles] = useState(true)
  const [includeMusic, setIncludeMusic] = useState(true)

  const [storyDraft, setStoryDraft] = useState(null)
  const [storyLoading, setStoryLoading] = useState(false)
  const [creating, setCreating] = useState(false)
  const [activeJob, setActiveJob] = useState(null)
  const [error, setError] = useState('')

  // Poll active background video job
  useEffect(() => {
    if (!activeJob || activeJob.status === 'completed' || activeJob.status === 'failed') {
      return
    }
    const timer = setInterval(async () => {
      try {
        const updated = await api.getVideo(activeJob.id)
        setActiveJob(updated)
        if (updated.status === 'completed' || updated.status === 'failed') {
          onVideoCreated?.()
        }
      } catch {
        // retry on next tick
      }
    }, 1800)
    return () => clearInterval(timer)
  }, [activeJob, onVideoCreated])

  const handleGenerateStory = async () => {
    if (prompt.trim().length < 5) {
      setError('Please enter a short story idea (at least 5 characters).')
      return
    }
    setError('')
    setStoryLoading(true)
    try {
      const data = await api.generateStory({
        prompt: prompt.trim(),
        style,
        duration,
        language,
        category,
      })
      setStoryDraft(data)
      if (data.music_mood) setMusicMood(data.music_mood)
    } catch (err) {
      setError(err.message || 'Could not generate story script.')
    } finally {
      setStoryLoading(false)
    }
  }

  const handleUpdateScene = (idx, field, value) => {
    if (!storyDraft) return
    const nextScenes = storyDraft.scenes.map((sc, i) =>
      i === idx ? { ...sc, [field]: value } : sc
    )
    setStoryDraft({ ...storyDraft, scenes: nextScenes })
  }

  const handleCreateVideo = async () => {
    if (prompt.trim().length < 5) {
      setError('Please describe your cartoon story first.')
      return
    }
    setError('')
    setCreating(true)
    try {
      const payload = {
        prompt: prompt.trim(),
        style,
        duration,
        aspect_ratio: aspectRatio,
        language,
        music_mood: musicMood,
        include_subtitles: includeSubtitles,
        include_music: includeMusic,
      }
      if (storyDraft) {
        payload.story_title = storyDraft.title
        payload.summary = storyDraft.summary
        payload.moral = storyDraft.moral
        payload.characters = storyDraft.characters
        payload.scenes = storyDraft.scenes
      }
      const created = await api.createVideo(payload)
      setActiveJob(created)
      onVideoCreated?.()
    } catch (err) {
      setError(err.message || 'Could not start video generation. Make sure the FastAPI backend is running on port 8000.')
    } finally {
      setCreating(false)
    }
  }

  const applyTemplate = (tpl) => {
    setPrompt(tpl.prompt)
    setStyle(tpl.style)
    setMusicMood(tpl.music_mood || 'playful')
    setCategory(tpl.category)
    setStoryDraft(null)
    setError('')
  }

  return (
    <div className="container studio-page">
      <div style={{ marginBottom: 22 }}>
        <span className="pill"><Wand2 size={14} /> AI Cartoon Video Generator</span>
        <h1 style={{ fontSize: 'clamp(1.9rem, 3.2vw, 2.6rem)', marginTop: 10 }}>
          Create Your Animated Story
        </h1>
        <p style={{ color: 'var(--text-muted)' }}>
          Generate the story script first to review/edit scenes, or click <strong>Generate Cartoon Video</strong> for one-click creation.
        </p>
      </div>

      {/* Quick template row */}
      <div className="example-prompts" style={{ justifyContent: 'flex-start', margin: '0 0 22px' }}>
        {EXAMPLE_PROMPTS.slice(0, 5).map((tpl) => (
          <button
            key={tpl.id}
            className="example-chip"
            onClick={() => applyTemplate(tpl)}
          >
            <Sparkles size={13} color="#c4b5fd" /> {tpl.title}
          </button>
        ))}
      </div>

      <div className="studio-grid">
        {/* LEFT: Generator Form */}
        <div className="panel">
          <div className="field-label">
            <span>Story Idea / Video Prompt</span>
            <span style={{ fontWeight: 500, color: 'var(--text-muted)', fontSize: '0.78rem' }}>
              {prompt.length}/1500
            </span>
          </div>
          <textarea
            className="textarea"
            maxLength={1500}
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Example: A thirsty crow named Kavi in a sunny Indian village drops pebbles into a clay pot until the water rises..."
          />

          <div className="field-label"><span>Cartoon Animation Style (7)</span></div>
          <div className="style-picker">
            {FALLBACK_STYLES.map((st) => (
              <button
                key={st.id}
                type="button"
                className={`style-option ${style === st.id ? 'active' : ''}`}
                onClick={() => setStyle(st.id)}
              >
                <div style={{ fontSize: '1.35rem', marginBottom: 4 }}>{STYLE_EMOJIS[st.id]}</div>
                {st.name.replace(' Animation', '').replace(' Cartoon Style', '')}
              </button>
            ))}
          </div>

          <div className="form-row">
            <div>
              <div className="field-label"><span>Duration</span></div>
              <div className="chip-group">
                {FALLBACK_DURATIONS.map((d) => (
                  <button
                    key={d}
                    type="button"
                    className={`toggle-chip ${duration === d ? 'active' : ''}`}
                    onClick={() => setDuration(d)}
                  >
                    {d}s
                  </button>
                ))}
              </div>
            </div>
            <div>
              <div className="field-label"><span>Aspect Ratio</span></div>
              <div className="chip-group">
                {FALLBACK_RATIOS.map((r) => (
                  <button
                    key={r.id}
                    type="button"
                    className={`toggle-chip ${aspectRatio === r.id ? 'active' : ''}`}
                    onClick={() => setAspectRatio(r.id)}
                    title={r.sub}
                  >
                    {r.id}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="form-row">
            <div>
              <div className="field-label"><span>Language (Voice & Subtitles)</span></div>
              <select
                className="select"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                {FALLBACK_LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.name} ({l.native_name})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <div className="field-label"><span>Story Category</span></div>
              <select
                className="select"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              >
                <option value="Kids Moral Story">Kids Moral Story</option>
                <option value="Panchatantra-Style Story">Panchatantra-Style Story</option>
                <option value="Educational Cartoon">Educational Cartoon</option>
                <option value="Fairytale Adventure">Fairytale Adventure</option>
                <option value="Bedtime Story">Bedtime Story</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div>
              <div className="field-label"><span>Background Music Mood</span></div>
              <select
                className="select"
                value={musicMood}
                onChange={(e) => setMusicMood(e.target.value)}
              >
                {FALLBACK_MOODS.map((m) => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>
            </div>
            <div>
              <div className="field-label"><span>Extras</span></div>
              <div className="chip-group">
                <button
                  type="button"
                  className={`toggle-chip ${includeSubtitles ? 'active' : ''}`}
                  onClick={() => setIncludeSubtitles(!includeSubtitles)}
                >
                  <Subtitles size={14} style={{ verticalAlign: 'middle', marginRight: 5 }} />
                  Subtitles
                </button>
                <button
                  type="button"
                  className={`toggle-chip ${includeMusic ? 'active' : ''}`}
                  onClick={() => setIncludeMusic(!includeMusic)}
                >
                  <Music size={14} style={{ verticalAlign: 'middle', marginRight: 5 }} />
                  Music
                </button>
              </div>
            </div>
          </div>

          {error && <div className="error-banner">{error}</div>}

          <div className="studio-actions">
            <button
              type="button"
              className="btn-secondary"
              onClick={handleGenerateStory}
              disabled={storyLoading || creating}
            >
              {storyLoading ? <Loader2 size={17} className="spin" /> : <BookOpen size={17} />}
              {storyLoading ? 'Writing Story...' : 'Generate Story Script'}
            </button>
            <button
              type="button"
              className="btn-primary"
              onClick={handleCreateVideo}
              disabled={creating || (activeJob && activeJob.status === 'generating')}
            >
              {creating ? <Loader2 size={17} className="spin" /> : <Film size={17} />}
              {creating ? 'Starting...' : 'Generate Cartoon Video'}
            </button>
          </div>
        </div>

        {/* RIGHT: Live Preview / Story Editor / Progress */}
        <div className="panel">
          {activeJob ? (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
                <h2 style={{ fontSize: '1.28rem' }}>{activeJob.title}</h2>
                <span className={`status-badge status-${activeJob.status}`} style={{ position: 'static' }}>
                  {activeJob.status}
                </span>
              </div>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: 6 }}>
                {activeJob.stage_message}
              </p>

              <div className="progress-bar-track">
                <div
                  className="progress-bar-fill"
                  style={{ width: `${activeJob.progress || 0}%` }}
                />
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                <span>Progress</span>
                <strong>{activeJob.progress || 0}%</strong>
              </div>

              {activeJob.status === 'failed' && activeJob.error_message && (
                <div className="error-banner">{activeJob.error_message}</div>
              )}

              {activeJob.status === 'completed' && activeJob.video_url && (
                <div style={{ marginTop: 14 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 7, color: '#6ee7b7', fontWeight: 700, fontSize: '0.9rem' }}>
                    <CheckCircle2 size={17} /> Ready to Preview & Download!
                  </div>
                  <video
                    className="video-player"
                    controls
                    src={api.mediaUrl(activeJob.video_url)}
                  />
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 12 }}>
                    <a className="btn-primary" href={api.downloadUrl(activeJob.id)} download>
                      <Download size={16} /> Download MP4
                    </a>
                    <button className="btn-secondary" onClick={onGoLibrary}>
                      Open Library
                    </button>
                    <button
                      className="btn-secondary"
                      onClick={() => setActiveJob(null)}
                    >
                      <RefreshCw size={15} /> Create Another
                    </button>
                  </div>
                </div>
              )}

              {activeJob.moral && (
                <div className="moral-box" style={{ marginTop: 16 }}>
                  <strong style={{ color: '#fde047' }}>Moral:</strong> {activeJob.moral}
                </div>
              )}

              <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)', marginTop: 8 }}>
                Story: <strong>{activeJob.story_provider}</strong> · Visuals: <strong>{activeJob.image_provider}</strong> · Voice: <strong>{activeJob.tts_provider}</strong>
              </div>
            </div>
          ) : storyDraft ? (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <span className="pill"><BookOpen size={13} /> Story Draft Ready ({storyDraft.scenes.length} Scenes)</span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>via {storyDraft.story_provider}</span>
              </div>
              <h2 style={{ fontSize: '1.35rem', marginTop: 10 }}>{storyDraft.title}</h2>
              <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: 4 }}>
                {storyDraft.summary}
              </p>

              <div className="moral-box">
                <strong style={{ display: 'inline-flex', alignItems: 'center', gap: 5, color: '#fde047' }}>
                  <Heart size={14} /> Moral:
                </strong>{' '}
                {storyDraft.moral}
              </div>

              {storyDraft.characters?.length > 0 && (
                <div style={{ marginBottom: 14 }}>
                  <div className="field-label" style={{ marginTop: 6 }}>
                    <span><Users size={14} style={{ verticalAlign: 'middle', marginRight: 5 }} />Consistent Characters</span>
                  </div>
                  {storyDraft.characters.map((ch, idx) => (
                    <div key={idx} className="scene-card" style={{ padding: '9px 12px' }}>
                      <strong style={{ color: '#f9a8d4', fontSize: '0.86rem' }}>{ch.name}</strong>
                      <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}> — {ch.visual_description}</span>
                    </div>
                  ))}
                </div>
              )}

              <div style={{ maxHeight: 360, overflowY: 'auto', paddingRight: 4 }}>
                {storyDraft.scenes.map((sc, idx) => (
                  <div key={idx} className="scene-card">
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.84rem', fontWeight: 700, marginBottom: 6 }}>
                      <span>Scene {sc.scene_number}: {sc.title}</span>
                      <span style={{ color: '#93c5fd' }}>{sc.duration_seconds}s</span>
                    </div>
                    <textarea
                      className="textarea"
                      style={{ minHeight: 58, fontSize: '0.84rem', padding: '8px 10px' }}
                      value={sc.narration}
                      onChange={(e) => handleUpdateScene(idx, 'narration', e.target.value)}
                    />
                    {sc.dialogue !== undefined && (
                      <input
                        className="input"
                        style={{ marginTop: 6, fontSize: '0.82rem', padding: '7px 10px' }}
                        placeholder="Optional dialogue line..."
                        value={sc.dialogue || ''}
                        onChange={(e) => handleUpdateScene(idx, 'dialogue', e.target.value)}
                      />
                    )}
                  </div>
                ))}
              </div>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: 8 }}>
                Edit any narration or dialogue above, then click <strong>Generate Cartoon Video</strong>.
              </p>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '56px 20px' }}>
              <div
                style={{
                  width: 78,
                  height: 78,
                  borderRadius: 24,
                  background: 'var(--grad-soft)',
                  border: '1px solid var(--border-strong)',
                  display: 'grid',
                  placeItems: 'center',
                  margin: '0 auto 16px',
                }}
              >
                <Film size={34} color="#c4b5fd" />
              </div>
              <h2 style={{ fontSize: '1.3rem', marginBottom: 8 }}>Your Preview Studio</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.92rem', maxWidth: 340, margin: '0 auto' }}>
                Click <strong>Generate Story Script</strong> to preview & edit scenes first, or hit{' '}
                <strong>Generate Cartoon Video</strong> to assemble your MP4 right away.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
