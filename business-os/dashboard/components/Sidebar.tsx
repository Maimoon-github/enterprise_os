'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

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
      <div className="footer-badge">
        cos-mesh only
      </div>
    </aside>
  );
}