export default function Page(){
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Error Handling</h1>
      <p>Errors return JSON: <code>{'{"error": string, "detail"?: string, "code"?: string}'}</code> with appropriate HTTP status.</p>
    </div>
  )
}


