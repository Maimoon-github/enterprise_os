export interface AgentEntry {
  id: string;
  name: string;
  domain: string;
  uiUrl: string;
  apiPort?: number;
  secondaryUi?: {
    label: string;
    url: string;
  };
  network: string;
  license: string;
  guardrails: string[];
  memLimit: string;
}

export const AGENTS: AgentEntry[] = [
  {
    id: "openbooks",
    name: "OpenBooks",
    domain: "Finance",
    uiUrl: "http://127.0.0.1:18100",
    apiPort: 18101,
    network: "net-finance",
    license: "AGPL-3.0",
    guardrails: ["AGPL isolated", "T4 disbursements withheld"],
    memLimit: "3.0G"
  },
  {
    id: "chattermate-chat",
    name: "chattermate.chat",
    domain: "Support",
    uiUrl: "http://127.0.0.1:18200",
    apiPort: 18201,
    network: "net-support",
    license: "Apache-2.0",
    guardrails: ["MCP_STDIO_ENABLED=false", "T3 refund HITL"],
    memLimit: "4.5G"
  },
  {
    id: "opengmb",
    name: "OpenGMB",
    domain: "Reputation",
    uiUrl: "http://127.0.0.1:18300",
    apiPort: 18301,
    network: "net-reputation",
    license: "MIT",
    guardrails: ["MP-03 </source> escape", "T2 review drafts"],
    memLimit: "2.5G"
  },
  {
    id: "chopify",
    name: "Chopify",
    domain: "Marketing",
    uiUrl: "http://127.0.0.1:18410",
    network: "net-marketing",
    license: "MIT",
    guardrails: ["UUID workdir", "No direct Postiz bridge"],
    memLimit: "6.5G (shared)"
  },
  {
    id: "postiz",
    name: "Postiz",
    domain: "Marketing",
    uiUrl: "http://127.0.0.1:18400",
    secondaryUi: {
      label: "Temporal UI",
      url: "http://127.0.0.1:18401"
    },
    network: "net-marketing",
    license: "AGPL-3.0",
    guardrails: ["AGPL isolated", "type='draft' only", "C4 analytics owner"],
    memLimit: "6.5G (shared)"
  },
  {
    id: "agentsdr",
    name: "AgentSDR",
    domain: "Sales",
    uiUrl: "http://127.0.0.1:18500",
    network: "net-sales",
    license: "MIT",
    guardrails: ["replicas: 1", "T3 call launch HITL"],
    memLimit: "2.0G"
  },
  {
    id: "inbox-zero",
    name: "inbox-zero",
    domain: "Inbox",
    uiUrl: "http://127.0.0.1:18600",
    network: "net-inbox",
    license: "AGPL-3.0 + DEC-02",
    guardrails: ["AGPL isolated", "MAIL_EXECUTE", "T3 send HITL"],
    memLimit: "3.75G"
  },
  {
    id: "lobbystack",
    name: "LobbyStack",
    domain: "Receptionist",
    uiUrl: "http://127.0.0.1:18700",
    secondaryUi: {
      label: "Worker",
      url: "http://127.0.0.1:18701"
    },
    network: "net-receptionist",
    license: "MIT",
    guardrails: ["lsk_ key only", "TCPA text_replies=false", "5m T3 urgent SMS"],
    memLimit: "4.0G"
  },
  {
    id: "compete",
    name: "Compete",
    domain: "Research",
    uiUrl: "http://127.0.0.1:18801",
    apiPort: 18800,
    network: "net-research",
    license: "MIT",
    guardrails: ["Bearer auth", "No direct GPTR bridge", "significance>=4"],
    memLimit: "3.5G (shared)"
  },
  {
    id: "gpt-researcher",
    name: "GPT-Researcher",
    domain: "Research",
    uiUrl: "http://127.0.0.1:18811",
    apiPort: 18810,
    network: "net-research",
    license: "Apache-2.0",
    guardrails: ["ws_mcp_configs=false", "cost cap $1.00", "untrusted_external"],
    memLimit: "3.5G (shared)"
  }
];

export const ARCHITECTURE_LAYERS = [
  "Chief of Staff",
  "Independent Agents",
  "Integration Layer",
  "Shared Intelligence",
  "Business Platform"
];

export const CORE_SERVICES = [
  { name: "shared-postgres", port: 15432 },
  { name: "shared-qdrant", port: 16333 },
  { name: "shared-redis", port: 16379 },
  { name: "platform-simulator", port: 18010 },
  { name: "chief-of-staff", port: 18000 }
];