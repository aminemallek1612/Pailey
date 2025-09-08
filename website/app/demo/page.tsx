"use client"
import { useMemo, useState } from 'react'

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000'

const useMock = () => process.env.NEXT_PUBLIC_USE_MOCK === '1'

export default function DemoPage(){
  const mock = useMock()
  const [agentId, setAgentId] = useState('agent_001')
  const [amount, setAmount] = useState(1000)
  const [currency, setCurrency] = useState('usd')
  const [log, setLog] = useState<string[]>([])
  const [checkoutUrl, setCheckoutUrl] = useState<string | null>(null)
  const [balance, setBalance] = useState<number | null>(null)

  const append = (line: string) => setLog(x => [line, ...x])

  const api = useMemo(() => ({
    async pay(){
      if (mock) return { payment_id: 'mock_tx', status: 'pending', checkout_url: 'https://example.com/checkout', amount_cents: amount, currency }
      const res = await fetch(`${API_BASE}/v1/pay`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Idempotency-Key': `web-${Date.now()}` }, body: JSON.stringify({ agent_id: agentId, amount_cents: amount, currency, purpose: 'Website demo' })})
      if(!res.ok) throw new Error(await res.text())
      return res.json()
    },
    async balance(){
      if (mock) return { agent_id: agentId, currency, balance_cents: 1200, balance_formatted: '$12.00' }
      const res = await fetch(`${API_BASE}/v1/balance?agent_id=${agentId}&currency=${currency}`)
      if(!res.ok) throw new Error(await res.text())
      return res.json()
    },
    async payout(){
      if (mock) return { payout_id: 'mock_payout', status: 'succeeded', amount_cents: 500, currency }
      const res = await fetch(`${API_BASE}/v1/payout`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Idempotency-Key': `web-${Date.now()}` }, body: JSON.stringify({ agent_id: agentId, amount_cents: 500, currency })})
      if(!res.ok) throw new Error(await res.text())
      return res.json()
    }
  }), [agentId, amount, currency, mock])

  return (
    <div className="grid md:grid-cols-2 gap-6 items-start">
      <div className="card space-y-4">
        <h1 className="text-2xl font-bold">Interactive Demo</h1>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <label className="space-y-1 col-span-2">
            <div>Agent ID</div>
            <input value={agentId} onChange={e=>setAgentId(e.target.value)} className="w-full bg-white/5 border border-white/10 rounded px-3 py-2" />
          </label>
          <label className="space-y-1">
            <div>Amount (cents)</div>
            <input type="number" value={amount} onChange={e=>setAmount(parseInt(e.target.value))} className="w-full bg:white/5 border border-white/10 rounded px-3 py-2" />
          </label>
          <label className="space-y-1">
            <div>Currency</div>
            <select value={currency} onChange={e=>setCurrency(e.target.value)} className="w-full bg-white/5 border border-white/10 rounded px-3 py-2">
              <option value="usd">usd</option>
            </select>
          </label>
        </div>
        <div className="flex gap-2">
          <button className="btn btn-primary" onClick={async()=>{
            try { const r = await api.pay(); setCheckoutUrl(r.checkout_url); append(`PAY: ${JSON.stringify(r)}`) } catch(e:any){ append(`ERROR: ${e.message}`) }
          }}>Initiate Payment</button>
          <button className="btn btn-secondary" onClick={async()=>{
            try{ const r = await api.balance(); setBalance(r.balance_cents); append(`BALANCE: ${JSON.stringify(r)}`) } catch(e:any){ append(`ERROR: ${e.message}`) }
          }}>Check Balance</button>
          <button className="btn btn-secondary" onClick={async()=>{
            try{ const r = await api.payout(); append(`PAYOUT: ${JSON.stringify(r)}`); const b = await api.balance(); setBalance(b.balance_cents); append(`BALANCE: ${JSON.stringify(b)}`) } catch(e:any){ append(`ERROR: ${e.message}`) }
          }}>Request Payout</button>
        </div>
        {checkoutUrl && (
          <div className="text-sm">Checkout URL: <a href={checkoutUrl} target="_blank" className="underline">Open Checkout</a></div>
        )}
        {balance !== null && (
          <div className="text-sm">Balance: {balance} cents</div>
        )}
      </div>

      <div className="card">
        <h2 className="font-semibold mb-2">Request / Response</h2>
        <div className="text-xs space-y-1">
          {log.map((l,i)=>(<div key={i} className="font-mono whitespace-pre-wrap text-white/80">{l}</div>))}
        </div>
      </div>
    </div>
  )
}


