const backendUrl = process.env.BACKEND_URL || process.env.NEXT_PUBLIC_BACKEND_URL || 'http://127.0.0.1:8000';

export async function DELETE(_request, { params }) {
  const { runId } = await params;
  const response = await fetch(`${backendUrl}/api/runs/${runId}`, {
    method: 'DELETE',
    cache: 'no-store',
  });
  const text = await response.text();
  return new Response(text, {
    status: response.status,
    headers: {
      'Content-Type': response.headers.get('Content-Type') || 'application/json',
    },
  });
}
