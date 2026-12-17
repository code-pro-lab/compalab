export async function getHealth(): Promise<string> {
  const response = await fetch('/api/health')
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  const data: { status: string } = await response.json()
  return data.status
}
