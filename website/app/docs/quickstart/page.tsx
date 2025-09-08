export default function Page(){
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Quickstart</h1>
      <ol>
        <li>Set NEXT_PUBLIC_API_BASE in <code>.env.local</code> (default http://localhost:8000)</li>
        <li>Start backend and Stripe webhooks (see repo README)</li>
        <li>Open the Demo and create a test payment</li>
      </ol>
      <pre><code>{`NEXT_PUBLIC_API_BASE=http://localhost:8000`}</code></pre>
    </div>
  )
}


