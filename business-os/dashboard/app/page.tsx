'use client';

import { useState, useEffect } from 'react';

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

interface Brief {
  generated_at: string;
  workflows: WorkflowStatus;
  approvals: ApprovalStatus;
  open_loops: OpenLoopStatus;
  recent_audit_entries: any[];
  cash_summary: any;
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
  workflow_id: string;
  traceparent: string;
}

export default function Home() {
  const [brief, setBrief] = useState<Brief | null>(null);
  const [approvals, setApprovals] = useState<ApprovalRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        // Fetch daily brief
        const briefResponse = await fetch('/api/cos/api/v1/briefs/daily');
        const briefData: Brief = await briefResponse.json();
        setBrief(briefData);
        
        // Fetch approvals
        const approvalsResponse = await fetch('/api/cos/api/v1/approvals');
        const approvalsData: ApprovalRecord[] = await approvalsResponse.json();
        setApprovals(approvalsData);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, []);

  const handleApprove = async (id: string) => {
    try {
      await fetch(`/api/cos/api/v1/approvals/${id}/approve`, { 
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ decided_by: "operator:dashboard" })
      });
      // Refresh data
      const briefResponse = await fetch('/api/cos/api/v1/briefs/daily');
      const briefData: Brief = await briefResponse.json();
      setBrief(briefData);
      
      const approvalsResponse = await fetch('/api/cos/api/v1/approvals');
      const approvalsData: ApprovalRecord[] = await approvalsResponse.json();
      setApprovals(approvalsData);
    } catch (error) {
      console.error('Error approving:', error);
    }
  };

  const handleReject = async (id: string) => {
    try {
      await fetch(`/api/cos/api/v1/approvals/${id}/reject`, { 
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ decided_by: "operator:dashboard" })
      });
      // Refresh data
      const briefResponse = await fetch('/api/cos/api/v1/briefs/daily');
      const briefData: Brief = await briefResponse.json();
      setBrief(briefData);
      
      const approvalsResponse = await fetch('/api/cos/api/v1/approvals');
      const approvalsData: ApprovalRecord[] = await approvalsResponse.json();
      setApprovals(approvalsData);
    } catch (error) {
      console.error('Error rejecting:', error);
    }
  };

  if (loading) {
    return <div className="p-8">Loading...</div>;
  }

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-8">Business OS Dashboard</h1>
      
      {brief && (
        <>
          {/* Daily Brief KPIs */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-blue-50 p-6 rounded-lg">
              <h2 className="text-xl font-semibold mb-2">Workflows</h2>
              <p className="text-3xl">{brief.workflows.total}</p>
              <div className="mt-2 text-sm">
                <p>Active: {brief.workflows.active}</p>
                <p>Paused: {brief.workflows.paused}</p>
                <p>Completed: {brief.workflows.completed}</p>
              </div>
            </div>
            <div className="bg-yellow-50 p-6 rounded-lg">
              <h2 className="text-xl font-semibold mb-2">Approvals</h2>
              <p className="text-3xl">{brief.approvals.total}</p>
              <div className="mt-2 text-sm">
                <p>Pending: {brief.approvals.pending}</p>
                <p>Approved: {brief.approvals.approved}</p>
                <p>Rejected: {brief.approvals.rejected}</p>
              </div>
            </div>
            <div className="bg-green-50 p-6 rounded-lg">
              <h2 className="text-xl font-semibold mb-2">Open Loops</h2>
              <p className="text-3xl">{brief.open_loops.total}</p>
              <div className="mt-2 text-sm">
                <p>Paused: {brief.open_loops.paused}</p>
                <p>Closed: {brief.open_loops.closed}</p>
                <p>Expired: {brief.open_loops.expired}</p>
              </div>
            </div>
          </div>

          {/* Open Loops Summary */}
          <div className="mb-8">
            <h2 className="text-2xl font-bold mb-4">Recent Audit Entries</h2>
            {brief.recent_audit_entries.length === 0 ? (
              <p>No recent audit entries</p>
            ) : (
              <div className="space-y-2">
                {brief.recent_audit_entries.slice(0, 5).map((entry, index) => (
                  <div key={index} className="border p-3 rounded">
                    <p><span className="font-semibold">Event:</span> {entry.event_type}</p>
                    <p><span className="font-semibold">Status:</span> {entry.status}</p>
                    <p><span className="font-semibold">Time:</span> {new Date(entry.timestamp).toLocaleString()}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Pending HITL Approval Cards */}
          <div className="mb-8">
            <h2 className="text-2xl font-bold mb-4">Pending HITL Approvals</h2>
            {approvals.filter(a => a.status === "pending").length === 0 ? (
              <p>No pending HITL approvals</p>
            ) : (
              <div className="space-y-4">
                {approvals
                  .filter(approval => approval.status === "pending")
                  .map((approval) => (
                    <div key={approval.id} className="border p-4 rounded-lg">
                      <h3 className="text-xl font-semibold">{approval.event_type}</h3>
                      <p className="mb-2">Agent: {approval.agent}</p>
                      <p className="text-sm text-gray-600 mb-4">Created: {new Date(approval.created_at).toLocaleString()}</p>
                      <div className="flex space-x-2">
                        <button 
                          onClick={() => handleApprove(approval.id)}
                          className="bg-green-500 hover:bg-green-700 text-white py-2 px-4 rounded"
                        >
                          Approve
                        </button>
                        <button 
                          onClick={() => handleReject(approval.id)}
                          className="bg-red-500 hover:bg-red-700 text-white py-2 px-4 rounded"
                        >
                          Reject
                        </button>
                      </div>
                    </div>
                  ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}