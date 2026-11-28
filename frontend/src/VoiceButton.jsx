import { useRef, useState } from 'react'

export default function VoiceButton({ onText }) {
  const [listening, setListening] = useState(false)
  const [lang, setLang] = useState('hi-IN')
  const [msg, setMsg] = useState('')
  const recRef = useRef(null)

  function toggle() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SR) {
      setMsg('Is browser mein voice support nahi hai. Chrome use karo.')
      return
    }
    if (listening) {
      recRef.current?.stop()
      return
    }
    const rec = new SR()
    rec.lang = lang
    rec.interimResults = false
    rec.onstart = () => {
      setListening(true)
      setMsg('')
    }
    rec.onend = () => setListening(false)
    rec.onerror = (e) => {
      setListening(false)
      setMsg('Mic error: ' + e.error)
    }
    rec.onresult = (e) => onText(e.results[0][0].transcript)
    recRef.current = rec
    rec.start()
  }

  return (
    <div className="voice">
      <button onClick={toggle} className={listening ? 'rec' : 'mic'}>
        {listening ? 'Sun raha hoon... (rokne ke liye dabao)' : 'Bolkar batao'}
      </button>
      <select value={lang} onChange={(e) => setLang(e.target.value)}>
        <option value="hi-IN">Hindi / Hinglish</option>
        <option value="en-IN">English (India)</option>
      </select>
      {msg && <span className="voice-msg">{msg}</span>}
    </div>
  )
}