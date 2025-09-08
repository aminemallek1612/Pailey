export default function Page(){
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Idempotency</h1>
      <p>For money-changing POST endpoints, send an <code>Idempotency-Key</code> header. The same key returns the same Transaction.</p>
    </div>
  )
}


