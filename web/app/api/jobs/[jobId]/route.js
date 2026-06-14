const backendUrl = process.env.BACKEND_URL || process.env.NEXT_PUBLIC_BACKEND_URL || 'http://127.0.0.1:8000';

export async function GET(_request, { params }) {
  const { jobId } = await params;
  const response = await fetch(`${backendUrl}/api/jobs/${jobId}`, { cache: 'no-store' });
  const text = await response.text();
  return new Response(text, {
    status: response.status,
    headers: {
      'Content-Type': response.headers.get('Content-Type') || 'application/json',
    },
  });
}
