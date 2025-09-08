export default function Diagram() {
  return (
    <div className="card">
      <svg viewBox="0 0 600 180" className="w-full h-40">
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerUnits="strokeWidth" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#818cf8" />
          </marker>
        </defs>
        <g fill="none" stroke="#818cf8" strokeWidth="2" markerEnd="url(#arrow)">
          <rect x="20" y="40" width="120" height="60" rx="10" fill="#1f2340" stroke="#444" />
          <text x="80" y="75" textAnchor="middle" fill="#fff">Agent</text>

          <rect x="200" y="40" width="120" height="60" rx="10" fill="#1f2340" stroke="#444" />
          <text x="260" y="75" textAnchor="middle" fill="#fff">Pailey API</text>

          <rect x="380" y="40" width="120" height="60" rx="10" fill="#1f2340" stroke="#444" />
          <text x="440" y="75" textAnchor="middle" fill="#fff">PSP (Stripe)</text>

          <rect x="200" y="120" width="120" height="40" rx="8" fill="#1f2340" stroke="#444" />
          <text x="260" y="145" textAnchor="middle" fill="#fff">Ledger</text>

          <line x1="140" y1="70" x2="200" y2="70" />
          <line x1="320" y1="70" x2="380" y2="70" />
          <line x1="260" y1="100" x2="260" y2="120" />
        </g>
      </svg>
    </div>
  )
}


