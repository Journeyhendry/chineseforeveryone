import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './styles/fonts.css'
import './styles/theme.css'
// Gaya dasar layar belajar & soal dimuat di sini (bukan di komponen) supaya selalu sesudah theme.css: modul bersama
// layar yang dimuat malas bisa dipisah ke potongan sendiri yang CSS-nya dimuat lebih dulu dan kalah dari .btn dkk.
import './pages/learn/learn.css'
import './pages/learn/quiz.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
