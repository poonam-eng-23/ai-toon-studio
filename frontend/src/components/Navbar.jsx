import React, { useState } from 'react'
import { Film, Home, Library, Menu, Sparkles, Wand2, X } from 'lucide-react'

export default function Navbar({ page, setPage, videoCount = 0 }) {
  const [menuOpen, setMenuOpen] = useState(false)

  const navigate = (target) => {
    setPage(target)
    setMenuOpen(false)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <button className="brand" onClick={() => navigate('home')} aria-label="AI TOON STUDIO Home">
          <div className="brand-icon">
            <Sparkles size={22} color="#fff" />
          </div>
          <div className="brand-text">
            <span className="brand-name">AI TOON STUDIO</span>
            <span className="brand-sub">Free Cartoon Creator</span>
          </div>
        </button>

        <nav className={`nav-links ${menuOpen ? 'open' : ''}`}>
          <button
            className={`nav-btn ${page === 'home' ? 'active' : ''}`}
            onClick={() => navigate('home')}
          >
            <Home size={16} /> Home
          </button>
          <button
            className={`nav-btn ${page === 'studio' ? 'active' : ''}`}
            onClick={() => navigate('studio')}
          >
            <Wand2 size={16} /> Create Video
          </button>
          <button
            className={`nav-btn ${page === 'library' ? 'active' : ''}`}
            onClick={() => navigate('library')}
          >
            <Library size={16} /> Library
            {videoCount > 0 && (
              <span
                style={{
                  background: 'var(--grad-primary)',
                  color: '#fff',
                  fontSize: '0.72rem',
                  padding: '1px 7px',
                  borderRadius: '999px',
                  fontWeight: 700,
                }}
              >
                {videoCount}
              </span>
            )}
          </button>
          <button
            className="btn-primary"
            style={{ padding: '9px 18px', fontSize: '0.88rem', borderRadius: '999px' }}
            onClick={() => navigate('studio')}
          >
            <Film size={16} /> Start Creating
          </button>
        </nav>

        <button
          className="mobile-menu-btn"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle Menu"
        >
          {menuOpen ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>
    </header>
  )
}
