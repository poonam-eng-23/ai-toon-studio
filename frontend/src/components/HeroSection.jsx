import React from 'react'
import { Sparkles, Wand2, PlayCircle } from 'lucide-react'
import { EXAMPLE_PROMPTS } from '../data/constants'

export default function HeroSection({ prompt, setPrompt, onStartCreate, onSelectExample }) {
  return (
    <section className="hero">
      <div className="container">
        <span className="pill">
          <Sparkles size={14} /> 100% Free & Open-Source · No Paid Credits Required
        </span>
        <h1>
          Turn Your Imagination Into <span className="gradient-text">Animated Stories</span>
        </h1>
        <p className="hero-sub">
          Write one simple idea and create charming children&apos;s moral stories, Panchatantra-style
          fables, and educational cartoons complete with scenes, narration, subtitles, and music.
        </p>

        <div className="hero-prompt-card">
          <textarea
            className="hero-textarea"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe your cartoon story... e.g. A thirsty crow named Kavi in a sunny Indian village drops pebbles into a clay pot until the water rises."
          />
          <div className="hero-prompt-footer">
            <div className="hero-quick-meta">
              <span className="hero-chip">7 Cartoon Styles</span>
              <span className="hero-chip">12+ Languages</span>
              <span className="hero-chip">Voice + Subtitles</span>
              <span className="hero-chip">MP4 Export</span>
            </div>
            <button
              className="btn-primary"
              onClick={onStartCreate}
            >
              <Wand2 size={18} /> Create Video
            </button>
          </div>
        </div>

        <div className="example-prompts">
          {EXAMPLE_PROMPTS.map((item) => (
            <button
              key={item.id}
              className="example-chip"
              onClick={() => onSelectExample(item)}
            >
              <PlayCircle size={14} color="#f472b6" />
              <span>{item.title}</span>
            </button>
          ))}
        </div>
      </div>
    </section>
  )
}
