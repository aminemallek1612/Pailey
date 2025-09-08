export default function Page(){
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Introduction</h1>
      <p>Pailey is a financial API that lets AI agents move money without custody. Payments are processed via Stripe. Pailey only orchestrates and writes confirmed events to an internal double-entry ledger.</p>
      <h2>Custody model</h2>
      <p>Pailey never holds funds. Money flows via PSPs (Stripe). Ledger entries are recorded only after confirmed events (e.g., webhooks).</p>
    </div>
  )
}


