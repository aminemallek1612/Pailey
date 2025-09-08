import { useState } from 'react'
import clsx from 'clsx'

const languages = ['curl', 'python', 'node'] as const

export default function CodeBlock({ samples }: { samples: Record<typeof languages[number], string> }) {
  const [active, setActive] = useState<typeof languages[number]>('curl')
  return (
    <div className="card">
      <div className="flex gap-2 mb-3">
        {languages.map(l => (
          <button key={l} onClick={() => setActive(l)} className={clsx('btn btn-secondary', active===l && 'bg-brand-600 text-white')}>
            {l}
          </button>
        ))}
      </div>
      <pre className="overflow-auto text-sm"><code>{samples[active]}</code></pre>
    </div>
  )
}


