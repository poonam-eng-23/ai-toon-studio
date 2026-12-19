import React, { useEffect, useState } from 'react'
import Navbar from './components/Navbar'
import HomePage from './pages/HomePage'
import StudioPage from './pages/StudioPage'
import LibraryPage from './pages/LibraryPage'
import { api } from './api'

export default function App() {
  const [page, setPage] = useState('home')
  const [prompt, setPrompt] = useState('')
  const [style, setStyle] = useState('indian_village')
  const [musicMood, setMusicMood] = useState('village_flute')
  const [videoCount, setVideoCount] = useState(0)

  const refreshCount = async () => {
    try {
      const list = await api.listVideos()
      setVideoCount(list.length)
    } catch {
      // backend may not be started yet during initial landing browse
    }
  }

  useEffect(() => {
    refreshCount()
  }, [])

  const handleSelectExample = (tpl) => {
    setPrompt(tpl.prompt)
    setStyle(tpl.style || '3d_cartoon')
    setMusicMood(tpl.music_mood || 'playful')
    setPage('studio')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const handlePickStyle = (styleId) => {
    setStyle(styleId)
    setPage('studio')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const handleStartCreate = () => {
    setPage('studio')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return (
    <div className="app-shell">
      <div className="bg-orb bg-orb-1" />
      <div className="bg-orb bg-orb-2" />
      <div className="bg-orb bg-orb-3" />

      <Navbar page={page} setPage={setPage} videoCount={videoCount} />

      <main style={{ position: 'relative', zIndex: 1 }}>
        {page === 'home' && (
          <HomePage
            prompt={prompt}
            setPrompt={setPrompt}
            onStartCreate={handleStartCreate}
            onSelectExample={handleSelectExample}
            onPickStyle={handlePickStyle}
          />
        )}
        {page === 'studio' && (
          <StudioPage
            prompt={prompt}
            setPrompt={setPrompt}
            style={style}
            setStyle={setStyle}
            musicMood={musicMood}
            setMusicMood={setMusicMood}
            onVideoCreated={refreshCount}
            onGoLibrary={() => setPage('library')}
          />
        )}
        {page === 'library' && (
          <LibraryPage
            onCreateNew={() => setPage('studio')}
            onCountChange={setVideoCount}
          />
        )}
      </main>

      <footer className="footer">
        <div className="container">
          <strong>AI TOON STUDIO</strong> — Built with free & open-source tools (React, Vite, FastAPI, SQLite, edge-tts & FFmpeg).
        </div>
      </footer>
    </div>
  )
}
