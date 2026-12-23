import { AGENTS, ARCHITECTURE_LAYERS, CORE_SERVICES } from '@/lib/agents';

const HUB_SPOKE_INVARIANTS = [
  'Zero horizontal spoke edges: domain bridges (net-*) never communicate directly with each other.',
  'Dashboard sits strictly on cos-mesh and proxies exclusively to chief-of-staff via COS_API_URL.',
  'Internal databases, Redis, Temporal, and queues remain isolated inside private net-<domain> bridges.',
  'AGPL-3.0 workloads (OpenBooks, Postiz, inbox-zero) run strictly in separate containers over HTTP/queue contracts.',
];

export default function ArchitecturePage() {
  return (
    <div>
      <h1 className="page-header">5-Layer Federated Architecture &amp; Isolation Map</h1>
      <p className="page-subtitle">
        Canonical topology, core infrastructure ports, and Docker network isolation boundaries
      </p>

      <section className="card">
        <h2 className="section-title">5 Architectural Layers</h2>
        <div className="arch-strip" style={{ marginBottom: 0 }}>
          {ARCHITECTURE_LAYERS.map((layer, index) => (
            <div key={layer} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span className="arch-layer">
                Layer {index + 1}: {layer}
              </span>
              {index < ARCHITECTURE_LAYERS.length - 1 && (
                <span className="arch-arrow">&rarr;</span>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="card">
        <h2 className="section-title">Hub-and-Spoke Isolation Invariants</h2>
        <ul className="guardrail-list">
          {HUB_SPOKE_INVARIANTS.map((invariant) => (
            <li key={invariant}>{invariant}</li>
          ))}
        </ul>
      </section>

      <section className="card">
        <h2 className="section-title">Core Services (cos-core / cos-mesh)</h2>
        <div className="grid-2">
          {CORE_SERVICES.map((service) => (
            <div key={service.name} className="card" style={{ marginBottom: 0 }}>
              <div className="badge-row">
                <span className="badge badge-info">127.0.0.1:{service.port}</span>
                <span className="badge badge-secondary">core</span>
              </div>
              <h3 style={{ margin: '0.4rem 0 0' }}>{service.name}</h3>
            </div>
          ))}
        </div>
      </section>

      <section className="card">
        <h2 className="section-title">Isolated Domain Spokes ({AGENTS.length} Agents)</h2>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Domain</th>
                <th>Agent</th>
                <th>Network</th>
                <th>UI / API</th>
                <th>License</th>
                <th>Memory Cap</th>
                <th>Guardrails</th>
              </tr>
            </thead>
            <tbody>
              {AGENTS.map((agent) => (
                <tr key={agent.id}>
                  <td>
                    <span className="badge badge-info">{agent.domain}</span>
                  </td>
                  <td>{agent.name}</td>
                  <td className="mono">{agent.network}</td>
                  <td className="mono">
                    <a href={agent.uiUrl} target="_blank" rel="noreferrer">
                      {agent.uiUrl}
                    </a>
                    {agent.apiPort ? ` (API :${agent.apiPort})` : ''}
                  </td>
                  <td>
                    <span className="badge badge-secondary">{agent.license}</span>
                  </td>
                  <td>{agent.memLimit}</td>
                  <td className="muted-text">{agent.guardrails.join(', ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
