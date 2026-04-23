import { NextRequest, NextResponse } from 'next/server';

export function middleware(request: NextRequest): NextResponse {
  const { pathname } = request.nextUrl;

  if (
    pathname.startsWith('/consent') ||
    pathname.startsWith('/patient') ||
    pathname.startsWith('/clinician') ||
    pathname.startsWith('/admin')
  ) {
    const authHeader = request.headers.get('authorization');
    const accessTokenCookie = request.cookies.get('access_token')?.value;

    if (!authHeader && !accessTokenCookie) {
      const loginUrl = new URL('/login', request.url);
      return NextResponse.redirect(loginUrl);
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/consent/:path*', '/patient/:path*', '/clinician/:path*', '/admin/:path*']
};
