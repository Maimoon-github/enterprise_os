'use client';

import { useState, useEffect, useCallback, useRef } from 'react';

type HealthState = 'checking' | 'online' | 'offline';

export default function StatusBadge() {
  const [status, setStatus] = useState<HealthState>('checking');
  const [refreshing, setRefreshing] = useState(false);
  const mountedRef = useRef(true);
  const activeControllerRef = useRef<AbortController | null>(null);

  const checkHealth = useCallback(async () => {
    if (activeControllerRef.current) {
      activeControllerRef.current.abort();
    }
    const controller = new AbortController();
    activeControllerRef.current = controller;
    const timeoutId = window.setTimeout(() => controller.abort(), 3000);

    setRefreshing(true);
    try {
      const response = await fetch('/api/cos/health', {
        signal: controller.signal,
        cache: 'no-store',
      });
      if (!mountedRef.current) return;
      setStatus(response.ok ? 'online' : 'offline');
    } catch {
      if (!mountedRef.current) return;
      setStatus('offline');
    } finally {
      window.clearTimeout(timeoutId);
      if (activeControllerRef.current === controller) {
        activeControllerRef.current = null;
      }
      if (mountedRef.current) {
        setRefreshing(false);
      }
    }
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    void checkHealth();
    const intervalId = window.setInterval(() => {
      void checkHealth();
    }, 15000);

    return () => {
      mountedRef.current = false;
      window.clearInterval(intervalId);
      if (activeControllerRef.current) {
        activeControllerRef.current.abort();
      }
    };
  }, [checkHealth]);

  const isOnline = status === 'online';
  const isOffline = status === 'offline';

  const label = isOnline
    ? 'CoS Online (:18000)'
    : isOffline
      ? 'CoS Offline'
      : 'Checking CoS…';

  const tooltip = isOffline
    ? 'Start chief-of-staff on :18000 (click to refresh)'
    : 'Chief of Staff health (:18000) — click to refresh';

  return (
    <button
      type="button"
      className={`status-badge ${isOnline ? 'is-online' : isOffline ? 'is-offline' : 'is-checking'}`}
      onClick={() => void checkHealth()}
      title={tooltip}
      aria-label={tooltip}
    >
      <span
        className={`status-dot ${isOnline ? 'online' : isOffline ? 'offline' : 'checking'}`}
        aria-hidden="true"
      />
      <span className="status-text">{label}</span>
      <span className={`status-refresh ${refreshing ? 'spinning' : ''}`} aria-hidden="true">
        ↻
      </span>
    </button>
  );
}
