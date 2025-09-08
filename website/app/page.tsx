import Link from 'next/link'
import Card from '@/components/Card'
import Diagram from '@/components/Diagram'

export default function Page() {
  return (
    <div className="space-y-10">
      <section className="text-center space-y-4">
        <h1 className="text-4xl font-bold tracking-tight">Pay rails for AI agents, without custody</h1>
        <p className="text-white/70 max-w-2xl mx-auto">Pailey orchestrates payments via Stripe test mode today. Funds never touch Pailey—money flows through PSPs; we post-confirmed entries to a double-entry ledger.</p>
        <div className="flex justify-center gap-3">
          <Link href="/docs/quickstart" className="btn btn-primary">Get Started</Link>
          <Link href="/demo" className="btn btn-secondary">Try the Demo</Link>
        </div>
      </section>

      <section>
        <Diagram />
      </section>

      <section className="grid md:grid-cols-3 gap-4">
        <Card title="Agent-native API">Simple endpoints for pay, request payment, payout, and balance. Built for autonomous agents.</Card>
        <Card title="Double-entry ledger & idempotency">Every confirmed money event posts symmetric entries; all money ops use Idempotency-Key.</Card>
        <Card title="Stripe integration">Stripe Checkout Sessions in test mode; verified idempotent webhooks; recon job for drift.</Card>
      </section>
    </div>
  )
}


