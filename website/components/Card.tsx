import { ReactNode } from 'react'

export default function Card({ title, children }: { title: string, children: ReactNode }) {
  return (
    <div className="card h-full">
      <h3 className="text-lg font-semibold mb-2">{title}</h3>
      <div className="text-white/80 text-sm">
        {children}
      </div>
    </div>
  )
}


