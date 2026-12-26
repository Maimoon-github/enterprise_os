import { NextRequest, NextResponse } from 'next/server';

const COS_API_URL = process.env.COS_API_URL ?? 'http://chief-of-staff:8000';

const WHITELISTED_PREFIXES = [
  'health',
  'api/v1/workflows',
  'api/v1/approvals',
  'api/v1/briefs/daily',
  'api/v1/agents',
] as const;

const FORWARDED_HEADERS = [
  'content-type',
  'traceparent',
  'x-idempotency-key',
] as const;

function resolveUpstreamUrl(request: NextRequest): string | null {
  const { pathname, search } = new URL(request.url);
  if (pathname.includes('..')) {
    return null;
  }

  let decodedPathname: string;
  try {
    decodedPathname = decodeURIComponent(pathname);
  } catch {
    return null;
  }

  if (decodedPathname.includes('..')) {
    return null;
  }

  const segments = decodedPathname.split('/').filter(Boolean);
  if (segments.some((segment) => segment === '..' || segment === '.')) {
    return null;
  }

  if (!decodedPathname.startsWith('/api/cos/')) {
    return null;
  }

  const subpath = decodedPathname.slice('/api/cos/'.length);
  const isWhitelisted = WHITELISTED_PREFIXES.some(
    (prefix) => subpath === prefix || subpath.startsWith(`${prefix}/`),
  );

  if (!isWhitelisted) {
    return null;
  }

  return `${COS_API_URL}/${subpath}${search}`;
}

async function forwardToCos(request: NextRequest, method: 'GET' | 'POST'): Promise<NextResponse> {
  const upstreamUrl = resolveUpstreamUrl(request);
  if (!upstreamUrl) {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 });
  }

  const headers: Record<string, string> = {};
  for (const name of FORWARDED_HEADERS) {
    const value = request.headers.get(name);
    if (value) {
      headers[name] = value;
    }
  }

  try {
    const init: RequestInit = { method, headers };
    if (method === 'POST') {
      init.body = await request.text();
    }

    const response = await fetch(upstreamUrl, init);
    const text = await response.text();
    const contentType = response.headers.get('content-type') ?? 'application/json';
    return new NextResponse(text, {
      status: response.status,
      headers: { 'content-type': contentType },
    });
  } catch {
    return NextResponse.json({ error: 'Upstream Chief of Staff unreachable' }, { status: 502 });
  }
}

export async function GET(request: NextRequest): Promise<NextResponse> {
  return forwardToCos(request, 'GET');
}

export async function POST(request: NextRequest): Promise<NextResponse> {
  return forwardToCos(request, 'POST');
}
