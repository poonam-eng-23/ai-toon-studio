import React from 'react'
import { ArrowRight, BookOpen, Film, Sparkles } from 'lucide-react'
import HeroSection from '../components/HeroSection'
import StylesGallery from '../components/StylesGallery'
import FeaturesSection from '../components/FeaturesSection'
import { EXAMPLE_PROMPTS } from '../data/constants'

export default function HomePage({
  prompt,
  setPrompt,
  onStartCreate,
  onSelectExample,
  onPickStyle,
}) {
  return (
    <div>
      <HeroSection
        prompt={prompt}
        setPrompt={setPrompt}
        onStartCreate={onStartCreate}
        onSelectExample={onSelectExample}
      />

      {/* How It Works Strip */}
      <section className="section" style={{ paddingTop: 28, paddingBottom: 20 }}>
        <div className="container">
          <div className="features-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))' }}>
            <div className="feature-card" style={{ textAlign: 'center' }}>
              <div className="feature-icon" style={{ margin: '0 auto 12px' }}><Sparkles size={21} /></div>
              <h3>1. Describe Your Idea</h3>
              <p>Type a simple story prompt or pick a Panchatantra / kids moral template.</p>
            </div>
            <div className="feature-card" style={{ textAlign: 'center' }}>
              <div className="feature-icon" style={{ margin: '0 auto 12px' }}><BookOpen size={21} /></div>
              <h3>2. Script & Characters</h3>
              <p>AI generates scenes, character descriptions, narration, dialogue & moral.</p>
            </div>
            <div className="feature-card" style={{ textAlign: 'center' }}>
              <div className="feature-icon" style={{ margin: '0 auto 12px' }}><Film size={21} /></div>
              <h3>3. Animate & Download</h3>
              <p>Scenes, voice, subtitles & music assemble into a playable MP4 video.</p>
            </div>
          </div>
        </div>
      </section>

      <StylesGallery onPickStyle={onPickStyle} />

      {/* Starter Story Templates */}
      <section className="section" style={{ paddingTop: 20 }}>
        <div className="container">
          <div className="section-header">
            <span className="pill">Starter Templates</span>
            <h2>Kids Moral & Panchatantra Stories</h2>
            <p>Click any ready-made template to load it into AI TOON STUDIO immediately.</p>
          </div>
          <div className="features-grid">
            {EXAMPLE_PROMPTS.map((tpl) => (
              <div key={tpl.id} className="feature-card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <span className="pill" style={{ alignSelf: 'flex-start', fontSize: '0.72rem' }}>
                  {tpl.category}
                </span>
                <h3>{tpl.title}</h3>
                <p style={{ flex: 1 }}>{tpl.prompt}</p>
                <button
                  className="btn-secondary"
                  style={{ alignSelf: 'flex-start', padding: '9px 15px', fontSize: '0.84rem' }}
                  onClick={() => onSelectExample(tpl)}
                >
                  Use Template <ArrowRight size={15} />
                </button>
              </div>
            ))}
          </div>
        </div>
      </section>

      <FeaturesSection />
    </div>
  )
}
