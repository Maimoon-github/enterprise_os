'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import StatusBadge from '@/components/StatusBadge';

export default function Sidebar() {
  const pathname = usePathname();

  const navItems = [
    { label: 'Overview', href: '/' },
    { label: 'Agents Directory', href: '/agents' },
    { label: 'Approvals', href: '/approvals' },
    { label: 'Workflows', href: '/workflows' },
    { label: 'Architecture', href: '/architecture' },
  ];

  return (
    <aside className="sidebar">
      <div>
        <div className="sidebar-brand">
          Chief of Staff
          <span>Business OS Control Plane</span>
        </div>
        <button
          type="button"
          className="search-launch-button"
          onClick={() => window.dispatchEvent(new Event('cos:open-palette'))}
          aria-label="Open command palette"
        >
          <span className="search-launch-label">Search / Launch…</span>
          <kbd className="kbd">⌘K</kbd>
        </button>
        <nav>
          <ul className="sidebar-nav">
            {navItems.map((item) => (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={pathname === item.href ? 'active' : ''}
                >
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </div>
      <div className="sidebar-footer">
        <StatusBadge />
        <div className="footer-badge">
          cos-mesh only
        </div>
      </div>
    </aside>
  );
}
