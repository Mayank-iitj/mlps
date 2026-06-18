# MPLS Guardian AI - Technical Specification

## Project Overview
- **Name**: MPLS Guardian AI
- **Type**: Enterprise Network Operations Platform
- **Core**: AI-Powered predictive copilot for MPLS network management
- **Target Users**: Telecom operators, defense networks, critical infrastructure

---

## Architecture

### Stack
- **Frontend**: React 18 + TypeScript + Vite + TailwindCSS + Framer Motion + React Flow + Recharts
- **Backend**: FastAPI + Python 3.11
- **Database**: SQLite (demo) / PostgreSQL ready
- **AI**: Cloud API (Gemini/OpenAI) + local fallback ready

### Project Structure
```
mpls-guardian-ai/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app entry
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # SQLite database
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── routes/           # API route modules
│   │   │   ├── network.py    # Topology + nodes
│   │   │   ├── telemetry.py  # Telemetry data
│   │   │   ├── predictions.py # ML predictions
│   │   │   ├── copilot.py    # AI Chat
│   │   │   ├── security.py   # Security threats
│   │   │   ├── rca.py        # Root cause analysis
│   │   │   ├── recovery.py   # Recovery advisor
│   │   │   └── reports.py    # Report generation
│   │   └── services/         # Business logic
│   │       ├── synth_data.py # Synthetic data generator
│   │       ├── ml_engine.py  # Prediction engine
│   │       └── ai_engine.py  # Copilot AI
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   ├── dashboard/
│   │   │   ├── digital-twin/
│   │   │   ├── copilot/
│   │   │   ├── predictions/
│   │   │   ├── security/
│   │   │   └── common/
│   │   ├── hooks/
│   │   ├── lib/
│   │   │   ├── api.ts
│   │   │   └── types.ts
│   │   └── styles/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
└── docker-compose.yml
```

---

## UI/UX Specification

### Design System
- **Theme**: Dark cyberpunk operations center
- **Primary Background**: `#0a0e17` (deep navy black)
- **Secondary Background**: `#111827` (card backgrounds)
- **Accent Primary**: `#00f0ff` (cyan glow)
- **Accent Secondary**: `#ff00aa` (magenta alerts)
- **Success**: `#00ff88` (neon green)
- **Warning**: `#ffaa00` (amber)
- **Danger**: `#ff3366` (red)
- **Glass Effect**: `backdrop-blur-xl bg-opacity-20`

### Typography
- **Headings**: "JetBrains Mono" (monospace, techy)
- **Body**: "Inter" (clean, readable)
- **Data**: "Fira Code" (code/numbers)

### Animations
- Page transitions: 300ms ease-out
- Card hover: scale(1.02) + glow
- Data pulse: keyframe animations
- Graph nodes: pulse effects
- Threat indicators: blinking red

---

## Module Specifications

### Module 1: Digital Twin Engine
- **Visualization**: React Flow graph
- **Node Types**: Router, Switch, Site, Datacenter
- **Edge Types**: MPLS Link, VPN Tunnel, Route Path
- **Features**: 
  - Auto-layout (dagre)
  - Node status colors (green/yellow/red/purple)
  - Traffic flow animation
  - Zoom/pan controls
  - Node selection + details panel

### Module 2: Telemetry Collection
- **Data Sources**: Simulated SNMP/Syslog/NetFlow
- **Metrics**: CPU, Memory, Temperature, Latency, Packet Loss, Bandwidth
- **Endpoints**:
  - `GET /api/telemetry/latest` - Latest readings per node
  - `GET /api/telemetry/history/{node_id}` - Historical data
  - `POST /api/telemetry/ingest` - Manual ingest

### Module 3: Predictive Failure Engine
- **Predictions**: Link failure, device failure, congestion, route instability
- **ML Models**: Pre-computed (demo mode)
- **Output**: Probability, confidence, time-to-failure, impact score
- **Endpoints**:
  - `GET /api/predictions` - All active predictions
  - `GET /api/predictions/{node_id}` - Specific node predictions

### Module 4: Network Time Machine
- **Simulation Modes**: +15m, +30m, +1h, +6h, +24h
- **Scenarios**: Traffic spike, router failure, fiber cut, link congestion
- **Output**: Predicted impact, affected sites, alternative routes
- **Endpoints**:
  - `POST /api/simulation/run` - Run simulation

### Module 5: AI Copilot
- **Interface**: Chat panel with message history
- **Features**: 
  - Natural language queries
  - Context-aware responses
  - Suggested prompts
- **Endpoints**:
  - `POST /api/copilot/chat` - Send message

### Module 6: Security Intelligence
- **Threats**: Route hijacking, leaks, unauthorized ads, config drift
- **Visualization**: Attack graph
- **Endpoints**:
  - `GET /api/security/threats` - Active threats
  - `GET /api/security/score` - Overall security score

### Module 7: Root Cause Analysis
- **Analysis**: Automatic incident explanation
- **Output**: Cause, reason, impact, recommendations
- **Endpoints**:
  - `GET /api/rca/incidents` - Active incidents
  - `GET /api/rca/analyze/{incident_id}` - Detailed analysis

### Module 8: Recovery Advisor
- **Recommendations**: Reroute, disable route, rollback, activate backup
- **Confidence scores**: Expected improvement, risk assessment
- **Endpoints**:
  - `GET /api/recovery/recommendations` - All recommendations

### Module 9: Executive Dashboard
- **KPI Cards**: Network Health, Risk Score, Predicted Failures, Threats, Availability
- **Charts**: Health trends, traffic heatmap, threat timeline
- **Live Updates**: WebSocket or polling

### Module 10: Report Generator
- **Formats**: PDF (via browser print), JSON export
- **Types**: Executive summary, incidents, compliance
- **Endpoints**:
  - `GET /api/reports/generate` - Generate report

---

## Database Schema

### Tables
- **nodes**: id, name, type, location, status, metadata
- **links**: id, source_id, target_id, type, bandwidth, status
- **telemetry**: id, node_id, metric, value, timestamp
- **predictions**: id, node_id, type, probability, confidence, eta, impact
- **incidents**: id, node_id, type, severity, status, created_at
- **threats**: id, type, score, status, affected_nodes, created_at

---

## Synthetic Data

### Network Topology (India-focused)
- 20 Routers: Mumbai, Delhi, Bangalore, Chennai, Kolkata, Hyderabad, Pune + regional
- 50 Branch sites across India
- 2 Datacenters: Mumbai DC1, Bangalore DC2
- 100+ MPLS links connecting them

### Sample Predictions
- R3-Mumbai-Core: 94% failure probability, 34min ETA
- Link-Delhi-Pune: 78% congestion, 2hr ETA
- Router-Bangalore-Edge: 45% CPU spike predicted

### Sample Threats
- Route hijack attempt detected: AS 65001
- Abnormal routing pattern: Router R7
- Config drift detected: Router R12

---

## API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/network/topology | Full network graph |
| GET | /api/network/nodes | All nodes |
| GET | /api/telemetry/latest | Latest metrics |
| GET | /api/predictions | Active predictions |
| POST | /api/simulation/run | Run time simulation |
| POST | /api/copilot/chat | AI chat |
| GET | /api/security/threats | Active threats |
| GET | /api/rca/incidents | Active incidents |
| GET | /api/recovery/recommendations | Recovery actions |
| GET | /api/reports/generate | Generate report |

---

## Acceptance Criteria

1. ✅ Dashboard loads with all KPI cards showing data
2. ✅ Digital twin displays network topology with interactive nodes
3. ✅ Clicking nodes shows detailed telemetry
4. ✅ Predictions panel shows failure probabilities
5. ✅ AI Copilot responds to queries
6. ✅ Security threats displayed with attack graph
7. ✅ Network Time Machine simulates scenarios
8. ✅ Reports can be generated
9. ✅ All UI has cyberpunk/glassmorphism styling
10. ✅ Application runs with single docker-compose up

---

## Demo Scripts

Pre-configured copilot queries:
- "What will fail next?"
- "Why is latency increasing?"
- "Which branch is most at risk?"
- "Show critical routers."
- "What happens if Router R7 fails?"
- "Recommend optimal reroute."