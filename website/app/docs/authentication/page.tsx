export default function Page(){
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Authentication</h1>
      <p>No global API key is required in the MVP. For idempotency, pass <code>Idempotency-Key</code> header on POST /v1/pay and /v1/payout. Webhooks verify Stripe signatures via <code>stripe-signature</code> header.</p>
    </div>
  )
}


