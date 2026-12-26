'use client';

import { useState, useEffect, useCallback } from 'react';
import { AGENTS, ARCHITECTURE_LAYERS, AgentEntry } from '@/lib/agents';

interface WorkflowStatus {
  total: number;
  active: number;
  paused: number;
  completed: number;
  rejected: number;
  denied: number;
  failed: number;
}

interface ApprovalStatus {
  total: number;
  pending: number;
  approved: number;
  rejected: number;
  denied: number;
  expired: number;
}

interface OpenLoopStatus {
  total: number;
  paused: number;
  closed: number;
  expired: number;
}

interface AuditEntry {
  event_type?: string;
  status?: string;
  timestamp?: string;
  agent?: string;
}

interface Brief {
  generated_at: string;
  workflows: WorkflowStatus;
  approvals: ApprovalStatus;
  open_loops: OpenLoopStatus;
  recent_audit_entries: AuditEntry[];
}

interface ApprovalRecord {
  id: string;
  event_type: string;
  agent: string;
  action: string;
  status: string;
  risk_tier: string;
  sla_minutes: number;
  created_at: string;
  expires_at: string;
  workflow_id: string | null;
  traceparent: string;
}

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

function getPortFromUrl(url: string): string {
  try {
    return new URL(url).port || '80';
  } catch {
    return '';
  }
}

export default function Home() {
  const [brief, setBrief] = useState<Brief | null>(null);
  const [approvals, setApprovals] = useState<ApprovalRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [offline, setOffline] = useState(false);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [agentStatuses, setAgentStatuses] = useState<Record<string, AgentStatus>>({});
  const [refreshingAgents, setRefreshingAgents] = useState(false);
  const [copiedAgentId, setCopiedAgentId] = useState<string | null>(null);

  const fetchAgentStatuses = useCallback(async () => {
    setRefreshingAgents(true);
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
      setRefreshingAgents(false);
    }
  }, []);

  const fetchData = useCallback(async () => {
    try {
      const [briefResponse, approvalsResponse] = await Promise.all([
        fetch('/api/cos/api/v1/briefs/daily'),
        fetch('/api/cos/api/v1/approvals'),
      ]);

      if (!briefResponse.ok || !approvalsResponse.ok) {
        setOffline(true);
        return;
      }

      const [briefData, approvalsData] = await Promise.all([
        briefResponse.json() as Promise<Brief>,
        approvalsResponse.json() as Promise<ApprovalRecord[]>,
      ]);

      setBrief(briefData);
      setApprovals(Array.isArray(approvalsData) ? approvalsData : []);
      setOffline(false);
    } catch {
      setOffline(true);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchData();
    void fetchAgentStatuses();
  }, [fetchData, fetchAgentStatuses]);

  const handleCopyCommand = async (id: string, command: string) => {
    try {
      await navigator.clipboard.writeText(command);
      setCopiedAgentId(id);
      window.setTimeout(() => {
        setCopiedAgentId((current) => (current === id ? null : current));
      }, 2000);
    } catch {
      setActionMessage(`Run command in business-os/: ${command}`);
    }
  };

  const handleDecision = async (id: string, decision: 'approve' | 'reject') => {
    try {
      const response = await fetch(`/api/cos/api/v1/approvals/${id}/${decision}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decided_by: 'operator:dashboard' }),
      });

      if (!response.ok) {
        setActionMessage(`Failed to ${decision} approval ${id} (HTTP ${response.status}).`);
        return;
      }

      setActionMessage(`Approval ${id} ${decision === 'approve' ? 'approved' : 'rejected'}.`);
      await fetchData();
    } catch {
      setOffline(true);
    }
  };

  const pendingApprovals = approvals.filter((approval) => approval.status === 'pending');

  return (
    <div>
      <h1 className="page-header">Executive Overview</h1>
      <p className="page-subtitle">
        Chief of Staff Control Plane &mdash; isolated hub-and-spoke operator console on cos-mesh
      </p>

      {offline && (
        <div className="offline-banner">
          Chief of Staff API offline or unreachable on :18000 &mdash; displaying static agent registry &amp; architecture layers.
        </div>
      )}

      {actionMessage && (
        <div className="card">
          <span>{actionMessage}</span>
        </div>
      )}

      {loading ? (
        <div className="card">
          <p className="muted-text">Loading Chief of Staff telemetry...</p>
        </div>
      ) : brief ? (
        <div className="kpi-grid">
          <div className="card">
            <h2 className="section-title">Workflows</h2>
            <div className="kpi-value">{brief.workflows.total}</div>
            <div className="kpi-meta">
              <span>Active: {brief.workflows.active}</span>
              <span>Paused: {brief.workflows.paused}</span>
              <span>Completed: {brief.workflows.completed}</span>
            </div>
          </div>

          <div className="card">
            <h2 className="section-title">Approvals</h2>
            <div className="kpi-value">{brief.approvals.total}</div>
            <div className="kpi-meta">
              <span>Pending: {brief.approvals.pending}</span>
              <span>Approved: {brief.approvals.approved}</span>
              <span>Rejected: {brief.approvals.rejected}</span>
            </div>
          </div>

          <div className="card">
            <h2 className="section-title">Open Loops</h2>
            <div className="kpi-value">{brief.open_loops.total}</div>
            <div className="kpi-meta">
              <span>Paused: {brief.open_loops.paused}</span>
              <span>Closed: {brief.open_loops.closed}</span>
              <span>Expired: {brief.open_loops.expired}</span>
            </div>
          </div>
        </div>
      ) : null}

      <section>
        <h2 className="section-title">5-Layer Architecture</h2>
        <div className="arch-strip">
          {ARCHITECTURE_LAYERS.map((layer, index) => (
            <div key={layer} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span className="arch-layer">
                L{index + 1}: {layer}
              </span>
              {index < ARCHITECTURE_LAYERS.length - 1 && (
                <span className="arch-arrow">&rarr;</span>
              )}
            </div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="section-title">Pending HITL Approvals ({pendingApprovals.length})</h2>
        {pendingApprovals.length === 0 ? (
          <div className="card">
            <p className="muted-text">
              {offline
                ? 'Connect Chief of Staff (:18000) to review live HITL approval requests.'
                : 'No pending HITL approvals.'}
            </p>
          </div>
        ) : (
          <div className="agents-grid">
            {pendingApprovals.map((approval) => (
              <div key={approval.id} className="card">
                <div className="badge-row">
                  <span className="badge badge-warning">{approval.risk_tier}</span>
                  <span className="badge badge-info">{approval.agent}</span>
                </div>
                <h3 style={{ margin: '0.4rem 0' }}>{approval.event_type}</h3>
                <p className="muted-text" style={{ margin: '0.25rem 0' }}>
                  Action: <span className="mono">{approval.action}</span>
                </p>
                <p className="muted-text" style={{ margin: '0.25rem 0' }}>
                  Expires: {new Date(approval.expires_at).toLocaleString()}
                </p>
                <div className="btn-row">
                  <button
                    type="button"
                    className="btn btn-success"
                    onClick={() => void handleDecision(approval.id, 'approve')}
                  >
                    Approve
                  </button>
                  <button
                    type="button"
                    className="btn btn-danger"
                    onClick={() => void handleDecision(approval.id, 'reject')}
                  >
                    Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '0.75rem',
            marginBottom: '0.9rem',
          }}
        >
          <h2 className="section-title" style={{ margin: 0 }}>
            Quick-Launch Isolated Agents ({AGENTS.length})
          </h2>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => void fetchAgentStatuses()}
            disabled={refreshingAgents}
            title="Re-probe live agent ports"
          >
            {refreshingAgents ? 'Refreshing…' : '↻ Refresh Status'}
          </button>
        </div>
        <div className="agents-grid">
          {AGENTS.map((agent: AgentEntry) => {
            const live = agentStatuses[agent.id];
            const isOnline = live?.online === true;
            const startCmd =
              live?.start_cmd ?? `docker compose --profile ${agent.domain.toLowerCase()} up -d`;
            const statusLabel = live ? (isOnline ? 'Online' : 'Offline') : 'Offline';

            return (
              <div key={agent.id} className="card">
                <div className="badge-row" style={{ alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                    <span className="badge badge-info">{agent.domain}</span>
                    <span className="badge badge-secondary">{agent.license}</span>
                    <span className="badge">:{getPortFromUrl(agent.uiUrl)}</span>
                  </div>
                  <span
                    className={`badge ${isOnline ? 'badge-success' : 'badge-secondary'}`}
                    style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
                  >
                    <span
                      className={`status-dot ${isOnline ? 'online' : 'offline'}`}
                      aria-hidden="true"
                    />
                    {statusLabel}
                  </span>
                </div>
                <h3 style={{ margin: '0.45rem 0 0.25rem' }}>{agent.name}</h3>
                <p className="muted-text mono" style={{ margin: '0 0 0.75rem' }}>
                  {agent.network} &bull; {agent.memLimit}
                </p>
                {!isOnline && (
                  <p className="muted-text mono" style={{ margin: '0 0 0.5rem', fontSize: '0.72rem' }}>
                    Profile stopped &mdash; <span style={{ color: '#cbd5e1' }}>{startCmd}</span>
                  </p>
                )}
                <div className="btn-row">
                  <a
                    href={agent.uiUrl}
                    target="_blank"
                    rel="noreferrer"
                    className={`btn ${isOnline ? 'btn-primary' : 'btn-secondary'}`}
                    title={isOnline ? `Open ${agent.name} UI` : `Agent offline — start with: ${startCmd}`}
                  >
                    Open UI ↗
                  </a>
                  {!isOnline && (
                    <button
                      type="button"
                      className="btn btn-secondary"
                      onClick={() => void handleCopyCommand(agent.id, startCmd)}
                      title={`Copy: ${startCmd}`}
                    >
                      {copiedAgentId === agent.id ? 'Copied!' : 'Copy Start Cmd'}
                    </button>
                  )}
                  {agent.secondaryUi && (
                    <a
                      href={agent.secondaryUi.url}
                      target="_blank"
                      rel="noreferrer"
                      className="btn btn-secondary"
                    >
                      {agent.secondaryUi.label}
                    </a>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
