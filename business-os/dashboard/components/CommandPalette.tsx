'use client';

import { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { AGENTS } from '@/lib/agents';

type PaletteKind = 'page' | 'agent' | 'secondary';

interface PaletteItem {
  id: string;
  kind: PaletteKind;
  label: string;
  subtitle: string;
  href: string;
  badge: string;
  keywords: string;
  external: boolean;
}

const DASHBOARD_PAGES: PaletteItem[] = [
  {
    id: 'page-overview',
    kind: 'page',
    label: 'Overview',
    subtitle: 'Executive KPIs, pending approvals & daily brief',
    href: '/',
    badge: 'Page',
    keywords: 'overview home brief kpi dashboard',
    external: false,
  },
  {
    id: 'page-agents',
    kind: 'page',
    label: 'Agents Directory',
    subtitle: '10 isolated business-os agents & guardrails',
    href: '/agents',
    badge: 'Page',
    keywords: 'agents directory mesh ports guardrails',
    external: false,
  },
  {
    id: 'page-approvals',
    kind: 'page',
    label: 'Approvals',
    subtitle: 'HITL queue for T2–T4 gated actions',
    href: '/approvals',
    badge: 'Page',
    keywords: 'approvals hitl queue sla approve reject',
    external: false,
  },
  {
    id: 'page-workflows',
    kind: 'page',
    label: 'Workflows',
    subtitle: 'Active, paused & completed orchestrations',
    href: '/workflows',
    badge: 'Page',
    keywords: 'workflows orchestrations runs status',
    external: false,
  },
  {
    id: 'page-architecture',
    kind: 'page',
    label: 'Architecture',
    subtitle: '5-layer topology & core cos-mesh services',
    href: '/architecture',
    badge: 'Page',
    keywords: 'architecture layers topology postgres qdrant redis',
    external: false,
  },
];

function extractPort(url: string): string {
  try {
    const parsed = new URL(url);
    return parsed.port ? `:${parsed.port}` : url;
  } catch {
    return url;
  }
}

function buildPaletteItems(): PaletteItem[] {
  const agentItems: PaletteItem[] = [];
  const secondaryItems: PaletteItem[] = [];

  for (const agent of AGENTS) {
    agentItems.push({
      id: `agent-${agent.id}`,
      kind: 'agent',
      label: agent.name,
      subtitle: `${agent.domain} · ${agent.network} · ${agent.guardrails.slice(0, 2).join(' · ')}`,
      href: agent.uiUrl,
      badge: extractPort(agent.uiUrl),
      keywords: `${agent.id} ${agent.name} ${agent.domain} ${agent.network} ${agent.license} ${agent.guardrails.join(' ')}`,
      external: true,
    });

    if (agent.secondaryUi) {
      const displayLabel =
        agent.secondaryUi.label === 'Temporal UI'
          ? 'Temporal UI'
          : `${agent.name} ${agent.secondaryUi.label}`;
      secondaryItems.push({
        id: `secondary-${agent.id}`,
        kind: 'secondary',
        label: displayLabel,
        subtitle: `${agent.name} Secondary UI · ${agent.domain}`,
        href: agent.secondaryUi.url,
        badge: extractPort(agent.secondaryUi.url),
        keywords: `${agent.name} ${agent.secondaryUi.label} ${displayLabel} ${agent.domain} secondary`,
        external: true,
      });
    }
  }

  return [...DASHBOARD_PAGES, ...agentItems, ...secondaryItems];
}

const ALL_ITEMS = buildPaletteItems();

function matchScore(item: PaletteItem, rawQuery: string): number {
  const query = rawQuery.trim().toLowerCase();
  if (!query) return 1;

  const label = item.label.toLowerCase();
  const haystack = `${label} ${item.subtitle.toLowerCase()} ${item.href.toLowerCase()} ${item.keywords.toLowerCase()}`;

  if (label.startsWith(query)) return 100;
  if (label.includes(query)) return 80;
  if (haystack.includes(query)) return 60;

  // Subsequence fuzzy match over label + href
  const fuzzyTarget = `${label} ${item.href.toLowerCase()}`;
  let qi = 0;
  for (let i = 0; i < fuzzyTarget.length && qi < query.length; i++) {
    if (fuzzyTarget[i] === query[qi]) {
      qi++;
    }
  }
  return qi === query.length ? 30 : 0;
}

export function CommandPaletteTrigger({ className = '' }: { className?: string }) {
  return (
    <button
      type="button"
      className={`search-launch-button ${className}`.trim()}
      onClick={() => window.dispatchEvent(new Event('cos:open-palette'))}
      aria-label="Open command palette"
    >
      <span className="search-launch-label">Search / Launch…</span>
      <kbd className="kbd">⌘K</kbd>
    </button>
  );
}

export default function CommandPalette() {
  const router = useRouter();
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLUListElement>(null);

  const filteredItems = useMemo(() => {
    if (!query.trim()) {
      return ALL_ITEMS;
    }
    return ALL_ITEMS.map((item) => ({ item, score: matchScore(item, query) }))
      .filter((entry) => entry.score > 0)
      .sort((a, b) => b.score - a.score)
      .map((entry) => entry.item);
  }, [query]);

  const closePalette = useCallback(() => {
    setIsOpen(false);
    setQuery('');
    setSelectedIndex(0);
  }, []);

  const openPalette = useCallback(() => {
    setIsOpen(true);
    setSelectedIndex(0);
  }, []);

  const activateItem = useCallback(
    (item: PaletteItem) => {
      closePalette();
      if (item.external) {
        window.open(item.href, '_blank', 'noopener,noreferrer');
      } else {
        router.push(item.href);
      }
    },
    [closePalette, router],
  );

  useEffect(() => {
    const handleOpenEvent = () => openPalette();
    window.addEventListener('cos:open-palette', handleOpenEvent);
    return () => window.removeEventListener('cos:open-palette', handleOpenEvent);
  }, [openPalette]);

  useEffect(() => {
    if (isOpen) {
      const id = window.setTimeout(() => {
        inputRef.current?.focus();
      }, 0);
      return () => window.clearTimeout(id);
    }
  }, [isOpen]);

  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  useEffect(() => {
    const listEl = listRef.current;
    if (!isOpen || !listEl) return;
    const activeEl = listEl.children[selectedIndex] as HTMLElement | undefined;
    if (activeEl && typeof activeEl.scrollIntoView === 'function') {
      activeEl.scrollIntoView({ block: 'nearest' });
    }
  }, [isOpen, selectedIndex]);

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        if (isOpen) {
          closePalette();
        } else {
          openPalette();
        }
        return;
      }

      if (!isOpen) return;

      if (event.key === 'Escape') {
        event.preventDefault();
        closePalette();
      } else if (event.key === 'ArrowDown') {
        event.preventDefault();
        if (filteredItems.length > 0) {
          setSelectedIndex((prev) => (prev + 1) % filteredItems.length);
        }
      } else if (event.key === 'ArrowUp') {
        event.preventDefault();
        if (filteredItems.length > 0) {
          setSelectedIndex((prev) => (prev - 1 + filteredItems.length) % filteredItems.length);
        }
      } else if (event.key === 'Enter' && filteredItems.length > 0) {
        event.preventDefault();
        const target = filteredItems[selectedIndex] ?? filteredItems[0];
        if (target) {
          activateItem(target);
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, filteredItems, selectedIndex, openPalette, closePalette, activateItem]);

  if (!isOpen) {
    return null;
  }

  return (
    <div
      className="command-palette-overlay"
      role="dialog"
      aria-modal="true"
      aria-label="Command palette"
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          closePalette();
        }
      }}
    >
      <div className="command-palette-content">
        <div className="command-palette-header">
          <svg
            className="command-palette-search-icon"
            xmlns="http://www.w3.org/2000/svg"
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Jump to page or launch agent UI…"
            className="command-palette-input"
            aria-label="Filter pages and agents"
          />
          <kbd className="kbd">esc</kbd>
        </div>

        {filteredItems.length > 0 ? (
          <ul ref={listRef} className="command-palette-list" role="listbox">
            {filteredItems.map((item, index) => {
              const isActive = index === selectedIndex;
              return (
                <li
                  key={item.id}
                  role="option"
                  aria-selected={isActive}
                  className={`command-palette-item ${isActive ? 'active' : ''}`}
                  onMouseEnter={() => setSelectedIndex(index)}
                  onClick={() => activateItem(item)}
                >
                  <div className="command-palette-item-main">
                    <div className="command-palette-item-title">
                      <span>{item.label}</span>
                      {item.external && (
                        <span className="command-palette-external" aria-hidden="true">
                          ↗
                        </span>
                      )}
                    </div>
                    <div className="command-palette-item-subtitle">{item.subtitle}</div>
                  </div>
                  <div className="command-palette-item-meta">
                    <span className={`badge ${item.kind === 'page' ? 'badge-info' : item.kind === 'secondary' ? 'badge-warning' : 'badge-secondary'}`}>
                      {item.badge}
                    </span>
                  </div>
                </li>
              );
            })}
          </ul>
        ) : (
          <div className="command-palette-empty">
            No pages or agents matching &ldquo;{query}&rdquo;
          </div>
        )}

        <div className="command-palette-footer">
          <span>
            <kbd className="kbd">↑↓</kbd> navigate
          </span>
          <span>
            <kbd className="kbd">↵</kbd> open
          </span>
          <span>
            <kbd className="kbd">esc</kbd> close
          </span>
        </div>
      </div>
    </div>
  );
}
