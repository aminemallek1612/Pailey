import openapi from '@/public/openapi.json'

function codeSamples(path: string, method: string) {
  const base = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000'
  const url = `${base}${path}`
  const samples = {
    curl: `curl -X ${method.toUpperCase()} "${url}" -H "Content-Type: application/json"`,
    python: `import requests\nresp = requests.${method}("${url}")\nprint(resp.json())`,
    node: `const res = await fetch("${url}", { method: "${method.toUpperCase()}" });\nconsole.log(await res.json());`
  }
  return samples
}

export default function Page(){
  const paths = (openapi as any).paths as Record<string, any>
  return (
    <div className="prose prose-invert max-w-none">
      <h1>Endpoints</h1>
      {Object.entries(paths).map(([path, def]) => (
        <section key={path} className="not-prose my-6 p-4 border border-white/10 rounded-lg">
          <h2 className="text-xl font-semibold mb-2">{path}</h2>
          {Object.entries(def).map(([method, mdef]: any) => (
            <div key={method} className="mb-4">
              <div className="text-sm uppercase text-white/60">{method}</div>
              <div className="text-white/80">{mdef.summary || mdef.description}</div>
              <pre className="mt-2 text-xs whitespace-pre-wrap">{JSON.stringify(codeSamples(path, method), null, 2)}</pre>
              {mdef.parameters && (
                <div className="mt-2">
                  <div className="text-sm font-semibold">Parameters</div>
                  <ul className="list-disc pl-6 text-sm text-white/70">
                    {mdef.parameters.map((p: any, i: number) => (
                      <li key={i}>{p.in} {p.name} {p.required ? '(required)' : ''}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))}
        </section>
      ))}
    </div>
  )
}


