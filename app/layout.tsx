import './globals.css';
import type { Metadata } from 'next';
import { ReactNode } from 'react';
import { QueryProvider } from '@/components/query-provider';

export const metadata: Metadata = {
  title: 'Lomba Suivi',
  description: 'Lomba Suivi Frontend'
};

type RootLayoutProps = {
  children: ReactNode;
};

export default function RootLayout({ children }: RootLayoutProps): JSX.Element {
  return (
    <html lang="en">
      <body>
        <QueryProvider>{children}</QueryProvider>
      </body>
    </html>
  );
}
