# MPLS Guardian AI

AI-Powered Air-Gapped Predictive Copilot for Secure MPLS Operations

![Platform](https://img.shields.io/badge/Platform-Vercel-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-18-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Quick Deploy to Vercel

### Option 1: One-Click Deploy (Recommended)

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/your-repo/mpls-guardian-ai)

1. Click the button above
2. Import your GitHub repository
3. Vercel will auto-detect both frontend and API
4. Deploy!

### Option 2: Manual Deploy

```bash
# Install Vercel CLI
npm i -g vercel

# Login to Vercel
vercel login

# Deploy
vercel --prod
```

## 📋 Features

| Module | Description |
|--------|-------------|
| **Digital Twin** | Interactive network topology visualization |
| **Predictions** | ML-powered failure predictions |
| **AI Copilot** | Natural language network queries |
| **Security** | Threat detection and attack graphs |
| **RCA** | Automated root cause analysis |
| **Recovery** | Automated remediation recommendations |
| **Simulation** | Network time machine scenarios |
| **Reports** | Executive & compliance reports |

## 🏗️ Architecture

```
mpls-guardian-ai/
├── api/                    # Vercel Python Serverless Functions
│   ├── app.py             # All API endpoints
│   ├── requirements.txt   # Python dependencies
│   └── vercel.toml        # Vercel config
├── frontend/              # React + Vite
│   ├── src/
│   │   ├── components/    # UI Components
│   │   └── lib/          # API client & types
│   └── package.json
├── vercel.json            # Vercel configuration
└── README.md
```

## 🛠️ Development

### Local Development

```bash
# Clone repository
git clone https://github.com/your-repo/mpls-guardian-ai.git
cd mpls-guardian-ai

# Start API (Terminal 1)
cd api
pip install -r requirements.txt
python app.py

# Start Frontend (Terminal 2)
cd frontend
npm install
npm run dev
```

### Building for Production

```bash
# Frontend build
cd frontend
npm install
npm run build

# The dist/ folder is ready for deployment
```

## 📝 API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/health` | Health check |
| `GET /api/network/topology` | Full network graph |
| `GET /api/network/dashboard-metrics` | KPI metrics |
| `GET /api/predictions` | All predictions |
| `GET /api/predictions/critical/list` | Critical predictions |
| `GET /api/security/threats` | Active threats |
| `GET /api/security/score` | Security score |
| `GET /api/rca/incidents` | Active incidents |
| `GET /api/rca/analyze/{id}` | Incident analysis |
| `GET /api/recovery/prioritized` | Recovery actions |
| `POST /api/copilot/chat` | AI chat |
| `GET /api/copilot/suggestions` | Chat suggestions |
| `POST /api/simulation/run` | Run simulation |
| `POST /api/reports/generate` | Generate report |

## 🎨 Demo Queries

Try these in the AI Copilot:
- "What will fail next?"
- "Why is latency increasing?"
- "Show critical routers"
- "Recommend optimal reroute"
- "What happens if Router R7 fails?"

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- React Flow for network visualization
- Recharts for data visualization
- Framer Motion for animations
- Vercel for hosting