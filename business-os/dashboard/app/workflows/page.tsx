'use client';

import { useState, useEffect } from 'react';

interface WorkflowRecord {
  id: string;
  event_type: string;
  status: string;
  traceparent: string;
  idempotency_key?: string | null;
  steps: Record<string, unknown>[];
  approval_ids: string[];
  created_at: string;
  updated_at: string;
  sla_expires_at?: string | null;
}

interface BriefSummary {
  open_loops?: {
    total: number;
    paused: number;
    closed: number;
    expired: number;
  };
}

function getStatusBadgeClass(status: string): string {
  if (status === 'completed') return 'badge badge-success';
  if (status === 'active' || status === 'paused') return 'badge badge-warning';
  if (status === 'rejected' || status === 'denied' || status === 'failed') return 'badge badge-danger';
  return 'badge badge-secondary';
}

export default function WorkflowsPage() {
  const [workflows, setWorkflows] = useState<WorkflowRecord[]>([]);
  const [briefData, setBriefData] = useState<BriefSummary | null>(null);
  const [isOffline, setIsOffline] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [workflowsResponse, briefResponse] = await Promise.all([
          fetch('/api/cos/api/v1/workflows'),
          fetch('/api/cos/api/v1/briefs/daily'),
        ]);

        if (!workflowsResponse.ok || !briefResponse.ok) {
          setIsOffline(true);
          return;
        }

        const [workflowsData, briefJson] = await Promise.all([
          workflowsResponse.json() as Promise<WorkflowRecord[]>,
          briefResponse.json() as Promise<BriefSummary>,
        ]);

        setWorkflows(Array.isArray(workflowsData) ? workflowsData : []);
        setBriefData(briefJson);
        setIsOffline(false);
      } catch {
        setIsOffline(true);
      } finally {
        setLoading(false);
      }
    };

    void fetchData();
  }, []);

  return (
    <div>
      <h1 className="page-header">Workflows &amp; Open Loops</h1>
      <p className="page-subtitle">
        Orchestrated Chief of Staff workflow runs, traceparent lineage, and unresolved operational loops
      </p>

      {isOffline && (
        <div className="offline-banner">
          Chief of Staff API offline or unreachable on :18000 &mdash; workflow state unavailable until CoS starts.
        </div>
      )}

      {briefData?.open_loops && (
        <div className="kpi-grid">
          <div className="card">
            <h2 className="section-title">Open Loops Total</h2>
            <div className="kpi-value">{briefData.open_loops.total}</div>
          </div>
          <div className="card">
            <h2 className="section-title">Paused Loops</h2>
            <div className="kpi-value">{briefData.open_loops.paused}</div>
          </div>
          <div className="card">
            <h2 className="section-title">Closed Loops</h2>
            <div className="kpi-value">{briefData.open_loops.closed}</div>
          </div>
          <div className="card">
            <h2 className="section-title">Expired Loops</h2>
            <div className="kpi-value">{briefData.open_loops.expired}</div>
          </div>
        </div>
      )}

      <div className="card table-wrap">
        <h2 className="section-title">Workflow Runs ({workflows.length})</h2>
        {loading ? (
          <p className="muted-text">Loading workflows...</p>
        ) : workflows.length === 0 ? (
          <p className="muted-text">No workflow runs recorded.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Event Type</th>
                <th>Status</th>
                <th>Steps</th>
                <th>Approvals</th>
                <th>Traceparent</th>
                <th>Updated</th>
              </tr>
            </thead>
            <tbody>
              {workflows.map((workflow) => (
                <tr key={workflow.id}>
                  <td className="mono">{workflow.id}</td>
                  <td>{workflow.event_type}</td>
                  <td>
                    <span className={getStatusBadgeClass(workflow.status)}>
                      {workflow.status}
                    </span>
                  </td>
                  <td>{workflow.steps?.length ?? 0}</td>
                  <td>{workflow.approval_ids?.length ?? 0}</td>
                  <td className="mono">{workflow.traceparent}</td>
                  <td>{new Date(workflow.updated_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
