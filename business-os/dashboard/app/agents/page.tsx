'use client';

import { useState, useEffect, useCallback } from 'react';
import { AGENTS, AgentEntry } from '@/lib/agents';

interface AgentStatus {
  id: string;
  name: string;
  domain: string;
  profile: string;
  ui_url: string;
  port: number;
  online: boolean;
  start_cmd: string;
}

const DOMAINS = [
  'All',
  'Finance',
  'Support',
  'Reputation',
  'Marketing',
  'Sales',
  'Inbox',
  'Receptionist',
  'Research',
] as const;

function getPortFromUrl(url: string): string {
  try {
    return new URL(url).port || '80';
  } catch {
    return '';
  }
}

export default function AgentsPage() {
  const [selectedDomain, setSelectedDomain] = useState<string>('All');
  const [agentStatuses, setAgentStatuses] = useState<Record<string, AgentStatus>>({});
  const [refreshing, setRefreshing] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const fetchAgentStatuses = useCallback(async () => {
    setRefreshing(true);
    try {
      const response = await fetch('/api/cos/api/v1/agents/status', { cache: 'no-store' });
      if (!response.ok) {
        return;
      }
      const data = (await response.json()) as AgentStatus[];
      if (Array.isArray(data)) {
        const mapped: Record<string, AgentStatus> = {};
        for (const item of data) {
          mapped[item.id] = item;
        }
        setAgentStatuses(mapped);
      }
    } catch {
      // Keep static fallback when Chief of Staff is unreachable
    } finally {
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    void fetchAgentStatuses();
  }, [fetchAgentStatuses]);

  const handleCopyCommand = async (id: string, command: string) => {
    try {
      await navigator.clipboard.writeText(command);
      setCopiedId(id);
      window.setTimeout(() => {
        setCopiedId((current) => (current === id ? null : current));
      }, 2000);
    } catch {
      // Ignore clipboard failure in non-secure contexts
    }
  };

  const filteredAgents: AgentEntry[] =
    selectedDomain === 'All'
      ? AGENTS
      : AGENTS.filter((agent) => agent.domain === selectedDomain);

  return (
    <div>
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '0.75rem',
        }}
      >
        <h1 className="page-header" style={{ marginBottom: '0.75rem', flex: 1 }}>
          Isolated Agents Directory
        </h1>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => void fetchAgentStatuses()}
          disabled={refreshing}
          title="Re-probe live agent ports"
        >
          {refreshing ? 'Refreshing…' : '↻ Refresh Status'}
        </button>
      </div>
      <p className="page-subtitle">
        Canonical localhost-only UI links, Docker bridge boundaries, and security guardrails across 8 domains
      </p>

      <div className="filter-pills">
        {DOMAINS.map((domain) => (
          <button
            key={domain}
            type="button"
            className={`pill ${selectedDomain === domain ? 'pill-active' : ''}`}
            onClick={() => setSelectedDomain(domain)}
          >
            {domain}
          </button>
        ))}
      </div>

      <div className="agents-grid">
        {filteredAgents.map((agent) => {
          const live = agentStatuses[agent.id];
          const isOnline = live?.online === true;
          const startCmd =
            live?.start_cmd ?? `docker compose --profile ${agent.domain.toLowerCase()} up -d`;

          return (
            <div key={agent.id} className="card">
              <div className="badge-row" style={{ alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                  <span className="badge badge-info">{agent.domain}</span>
                  <span className="badge badge-secondary">{agent.license}</span>
                  <span className="badge">UI :{getPortFromUrl(agent.uiUrl)}</span>
                  {agent.apiPort && <span className="badge">API :{agent.apiPort}</span>}
                </div>
                <span
                  className={`badge ${isOnline ? 'badge-success' : 'badge-secondary'}`}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
                >
                  <span
                    className={`status-dot ${isOnline ? 'online' : 'offline'}`}
                    aria-hidden="true"
                  />
                  {isOnline ? 'Online' : 'Offline'}
                </span>
              </div>

              <h2 style={{ margin: '0.5rem 0 0.25rem', fontSize: '1.15rem' }}>{agent.name}</h2>
              <p className="muted-text mono" style={{ margin: '0 0 0.5rem' }}>
                Network: {agent.network} &bull; Memory: {agent.memLimit}
              </p>

              <p className="muted-text mono" style={{ margin: '0 0 0.5rem', fontSize: '0.72rem' }}>
                {startCmd}
              </p>

              <div className="btn-row" style={{ marginBottom: '0.75rem' }}>
                <a
                  href={agent.uiUrl}
                  target="_blank"
                  rel="noreferrer"
                  className={`btn ${isOnline ? 'btn-primary' : 'btn-secondary'}`}
                  title={isOnline ? `Launch ${agent.name} UI` : `Agent offline — start with: ${startCmd}`}
                >
                  Launch {agent.name} ↗
                </a>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => void handleCopyCommand(agent.id, startCmd)}
                  title={`Copy: ${startCmd}`}
                >
                  {copiedId === agent.id ? 'Copied!' : 'Copy Start Cmd'}
                </button>
                {agent.secondaryUi && (
                  <a
                    href={agent.secondaryUi.url}
                    target="_blank"
                    rel="noreferrer"
                    className="btn btn-secondary"
                  >
                    {agent.secondaryUi.label} (:{getPortFromUrl(agent.secondaryUi.url)})
                  </a>
                )}
              </div>

              <div>
                <strong style={{ fontSize: '0.8rem' }}>Guardrails</strong>
                <ul className="guardrail-list">
                  {agent.guardrails.map((guardrail) => (
                    <li key={guardrail}>{guardrail}</li>
                  ))}
                </ul>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
