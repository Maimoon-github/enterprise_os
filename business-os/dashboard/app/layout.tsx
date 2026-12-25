import './globals.css';
import type { Metadata } from 'next';
import Sidebar from '@/components/Sidebar';
import CommandPalette from '@/components/CommandPalette';

export const metadata: Metadata = {
  title: 'Chief of Staff — Business OS Control Plane',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <div className="layout-grid">
          <Sidebar />
          <main className="main-content">
            {children}
          </main>
        </div>
        <CommandPalette />
      </body>
    </html>
  );
}