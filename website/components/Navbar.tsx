import Link from 'next/link'

export default function Navbar() {
  return (
    <header className="border-b border-white/10 bg-white/5">
      <div className="container flex items-center justify-between py-4">
        <Link href="/" className="text-xl font-semibold">Pailey</Link>
        <nav className="flex items-center gap-4 text-sm">
          <Link href="/docs" className="hover:underline">Docs</Link>
          <Link href="/demo" className="hover:underline">Demo</Link>
          <a href="https://vercel.com/new" className="btn btn-secondary">Deploy</a>
        </nav>
      </div>
    </header>
  )
}


