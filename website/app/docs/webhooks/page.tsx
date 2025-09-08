export default function Page(){
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Webhooks</h1>
      <p>Send Stripe events to <code>POST /v1/webhook/stripe</code>. We verify <code>stripe-signature</code> with <code>STRIPE_WEBHOOK_SECRET</code> and ensure idempotency using the Stripe event id.</p>
    </div>
  )
}


