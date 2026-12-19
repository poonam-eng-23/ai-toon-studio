import React from 'react'
import { Palette } from 'lucide-react'
import { FALLBACK_STYLES, STYLE_EMOJIS, STYLE_GRADIENTS } from '../data/constants'

export default function StylesGallery({ onPickStyle }) {
  return (
    <section className="section">
      <div className="container">
        <div className="section-header">
          <span className="pill">
            <Palette size={14} /> 7 Animation Styles
          </span>
          <h2>Pick a Look Kids Instantly Love</h2>
          <p>
            From Pixar-inspired 3D worlds to warm Indian village Panchatantra art — click any style
            to open it straight in the studio.
          </p>
        </div>

        <div className="styles-grid">
          {FALLBACK_STYLES.map((st) => (
            <button
              key={st.id}
              className="style-card"
              onClick={() => onPickStyle(st.id)}
            >
              <div
                className="style-preview"
                style={{ background: STYLE_GRADIENTS[st.id] }}
              >
                <span aria-hidden="true">{STYLE_EMOJIS[st.id]}</span>
              </div>
              <div className="style-body">
                <h3>{st.name}</h3>
                <p>{st.description}</p>
              </div>
            </button>
          ))}
        </div>
      </div>
    </section>
  )
}
