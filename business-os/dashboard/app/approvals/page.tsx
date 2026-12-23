'use client';

import { useState, useEffect, useCallback } from 'react';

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
  decided_at?: string | null;
  decided_by?: string | null;
  workflow_id?: string | null;
  traceparent: string;
}

const STATUS_OPTIONS = ['All', 'pending', 'approved', 'rejected', 'denied'] as const;

function getRiskBadgeClass(riskTier: string): string {
  if (riskTier === 'T3') return 'badge badge-danger';
  if (riskTier === 'T2') return 'badge badge-warning';
  return 'badge badge-success';
}

function getStatusBadgeClass(status: string): string {
  if (status === 'approved') return 'badge badge-success';
  if (status === 'pending') return 'badge badge-warning';
  if (status === 'rejected' || status === 'denied') return 'badge badge-danger';
  return 'badge badge-secondary';
}

export default function ApprovalsPage() {
  const [approvals, setApprovals] = useState<ApprovalRecord[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>('All');
  const [isOffline, setIsOffline] = useState(false);
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  const fetchApprovals = useCallback(async () => {
    try {
      const response = await fetch('/api/cos/api/v1/approvals');
      if (!response.ok) {
        setIsOffline(true);
        return;
      }
      const data = (await response.json()) as ApprovalRecord[];
      setApprovals(Array.isArray(data) ? data : []);
      setIsOffline(false);
    } catch {
      setIsOffline(true);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchApprovals();
  }, [fetchApprovals]);

  const handleDecision = async (id: string, decision: 'approve' | 'reject') => {
    try {
      const response = await fetch(`/api/cos/api/v1/approvals/${id}/${decision}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decided_by: 'operator:dashboard' }),
      });

      if (!response.ok) {
        setFeedback(`Decision failed for ${id} (HTTP ${response.status}).`);
        return;
      }

      setFeedback(`Approval ${id} marked ${decision === 'approve' ? 'approved' : 'rejected'}.`);
      await fetchApprovals();
    } catch {
      setIsOffline(true);
    }
  };

  const filteredApprovals =
    statusFilter === 'All'
      ? approvals
      : approvals.filter((approval) => approval.status === statusFilter);

  return (
    <div>
      <h1 className="page-header">HITL Approval Queue</h1>
      <p className="page-subtitle">
        Human-in-the-loop gate decisions for T2/T3 agent actions with SLA expiry enforcement
      </p>

      {isOffline && (
        <div className="offline-banner">
          Chief of Staff API offline or unreachable on :18000 &mdash; approval queue unavailable until CoS starts.
        </div>
      )}

      {feedback && (
        <div className="card">
          <span>{feedback}</span>
        </div>
      )}

      <div className="filter-pills">
        {STATUS_OPTIONS.map((status) => (
          <button
            key={status}
            type="button"
            className={`pill ${statusFilter === status ? 'pill-active' : ''}`}
            onClick={() => setStatusFilter(status)}
          >
            {status.charAt(0).toUpperCase() + status.slice(1)}
          </button>
        ))}
      </div>

      <div className="card table-wrap">
        {loading ? (
          <p className="muted-text">Loading approvals...</p>
        ) : filteredApprovals.length === 0 ? (
          <p className="muted-text">No approval records matching filter.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Agent / Action</th>
                <th>Event Type</th>
                <th>Risk Tier</th>
                <th>Status</th>
                <th>Created</th>
                <th>Expires</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredApprovals.map((approval) => (
                <tr key={approval.id}>
                  <td className="mono">{approval.id}</td>
                  <td>
                    <div>{approval.agent}</div>
                    <div className="muted-text mono">{approval.action}</div>
                  </td>
                  <td>{approval.event_type}</td>
                  <td>
                    <span className={getRiskBadgeClass(approval.risk_tier)}>
                      {approval.risk_tier}
                    </span>
                  </td>
                  <td>
                    <span className={getStatusBadgeClass(approval.status)}>
                      {approval.status}
                    </span>
                  </td>
                  <td>{new Date(approval.created_at).toLocaleString()}</td>
                  <td>{new Date(approval.expires_at).toLocaleString()}</td>
                  <td>
                    {approval.status === 'pending' ? (
                      <div className="btn-row" style={{ marginTop: 0 }}>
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
                    ) : (
                      <span className="muted-text">
                        {approval.decided_by || 'Resolved'}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
