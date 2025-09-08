export default function Footer() {
  return (
    <footer className="border-t border-white/10 mt-10">
      <div className="container py-6 text-sm text-white/60">
        © {new Date().getFullYear()} Pailey. Built on FastAPI, Stripe, and Postgres.
      </div>
    </footer>
  )
}


