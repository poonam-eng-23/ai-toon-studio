import React from 'react'
import {
  BookOpen,
  Film,
  Globe2,
  Mic,
  Music,
  ShieldCheck,
  Sparkles,
  Users,
} from 'lucide-react'

const FEATURES = [
  {
    icon: BookOpen,
    title: 'AI Story & Script Generator',
    desc: 'Turns a one-line prompt into a full story, scene-by-scene script, narration, dialogue, and moral lesson.',
  },
  {
    icon: Users,
    title: 'Character Consistency Bible',
    desc: 'Creates locked visual character descriptions and a consistent generation seed shared across every scene.',
  },
  {
    icon: Globe2,
    title: '12+ Languages & Subtitles',
    desc: 'English, Hindi, Kannada, Marathi, Tamil, Telugu, Malayalam, Bengali, Gujarati, Punjabi, Urdu, and Odia.',
  },
  {
    icon: Mic,
    title: 'Free Neural Voice Narration',
    desc: 'Uses free Microsoft Neural Voices via edge-tts with gTTS fallback and clean offline audio safety.',
  },
  {
    icon: Music,
    title: 'Royalty-Free Background Music',
    desc: 'Built-in procedural music synthesizer creates warm playful, fairytale, village, lullaby, and adventure tracks.',
  },
  {
    icon: Film,
    title: 'Real FFmpeg MP4 Assembly',
    desc: 'Combines Ken Burns zoom/pan animation, stylized subtitles, narration, and ducked music into ready-to-share MP4s.',
  },
  {
    icon: ShieldCheck,
    title: 'Zero Paid Subscriptions',
    desc: 'Runs locally on Windows with SQLite, FastAPI, React, and FFmpeg — no website-builder credits or mandatory API keys.',
  },
  {
    icon: Sparkles,
    title: 'Panchatantra & Moral Templates',
    desc: 'One-click starter templates for kids moral stories, educational cartoons, and original Panchatantra fables.',
  },
]

export default function FeaturesSection() {
  return (
    <section className="section">
      <div className="container">
        <div className="section-header">
          <span className="pill">Built for Creators, Parents & Teachers</span>
          <h2>Everything Needed to Produce Cartoon Videos</h2>
          <p>
            Honest, open-source architecture that works out of the box today and stays ready for
            future AI video models.
          </p>
        </div>

        <div className="features-grid">
          {FEATURES.map((f) => {
            const Icon = f.icon
            return (
              <div key={f.title} className="feature-card">
                <div className="feature-icon">
                  <Icon size={22} />
                </div>
                <h3>{f.title}</h3>
                <p>{f.desc}</p>
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
