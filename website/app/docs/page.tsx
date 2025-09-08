import Link from 'next/link'

export default function DocsIndex() {
  return (
    <div className="space-y-4">
      <h1 className="text-3xl font-bold">Docs</h1>
      <p className="text-white/70">Start with the Quickstart, then explore endpoints, webhooks, and idempotency.</p>
      <ul className="list-disc pl-6 space-y-1">
        <li><Link href="/docs/introduction" className="hover:underline">Introduction</Link></li>
        <li><Link href="/docs/quickstart" className="hover:underline">Quickstart</Link></li>
        <li><Link href="/docs/authentication" className="hover:underline">Authentication</Link></li>
        <li><Link href="/docs/endpoints" className="hover:underline">Endpoints</Link></li>
        <li><Link href="/docs/webhooks" className="hover:underline">Webhooks</Link></li>
        <li><Link href="/docs/idempotency" className="hover:underline">Idempotency</Link></li>
        <li><Link href="/docs/errors" className="hover:underline">Errors</Link></li>
        <li><Link href="/docs/faq" className="hover:underline">FAQ</Link></li>
        <li><Link href="/docs/changelog" className="hover:underline">Changelog</Link></li>
      </ul>
    </div>
  )
}


