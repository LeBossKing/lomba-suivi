'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { getStoredRole } from '@/lib/auth';
import { UserRole } from '@/lib/types';

function Item({ href, label }: { href: string; label: string }): JSX.Element {
  const pathname = usePathname();
  const active = pathname === href;
  return (
    <Link
      href={href}
      className={`block rounded px-3 py-2 text-sm ${active ? 'bg-slate-900 text-white' : 'text-slate-700 hover:bg-slate-100'}`}
    >
      {label}
    </Link>
  );
}

export function Sidebar(): JSX.Element {
  const role = getStoredRole();

  return (
    <aside className="w-64 border-r border-slate-200 bg-white p-4">
      <h2 className="mb-4 text-lg font-semibold">Lomba Suivi</h2>
      <nav className="space-y-2">
        {role === UserRole.PATIENT ? <Item href="/patient/dashboard" label="Dashboard" /> : null}
        {role === UserRole.CLINICIAN ? <Item href="/clinician/dashboard" label="Dashboard" /> : null}
        <Item href="/consent" label="Consent" />
        {role === UserRole.ADMIN ? <Item href="/admin/users" label="Admin Users" /> : null}
      </nav>
    </aside>
  );
}
