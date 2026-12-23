'use client';

import { useState } from 'react';
import { AGENTS, AgentEntry } from '@/lib/agents';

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

  const filteredAgents: AgentEntry[] =
    selectedDomain === 'All'
      ? AGENTS
      : AGENTS.filter((agent) => agent.domain === selectedDomain);

  return (
    <div>
      <h1 className="page-header">Isolated Agents Directory</h1>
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
        {filteredAgents.map((agent) => (
          <div key={agent.id} className="card">
            <div className="badge-row">
              <span className="badge badge-info">{agent.domain}</span>
              <span className="badge badge-secondary">{agent.license}</span>
              <span className="badge">UI :{getPortFromUrl(agent.uiUrl)}</span>
              {agent.apiPort && <span className="badge">API :{agent.apiPort}</span>}
            </div>

            <h2 style={{ margin: '0.5rem 0 0.25rem', fontSize: '1.15rem' }}>{agent.name}</h2>
            <p className="muted-text mono" style={{ margin: '0 0 0.5rem' }}>
              Network: {agent.network} &bull; Memory: {agent.memLimit}
            </p>

            <div className="btn-row" style={{ marginBottom: '0.75rem' }}>
              <a
                href={agent.uiUrl}
                target="_blank"
                rel="noreferrer"
                className="btn btn-primary"
              >
                Launch {agent.name}
              </a>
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
        ))}
      </div>
    </div>
  );
}
