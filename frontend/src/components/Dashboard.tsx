import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  Activity,
  Shield,
  AlertTriangle,
  TrendingUp,
  Server,
  Wifi,
  Cpu,
  Zap,
  CheckCircle,
  XCircle,
  Clock
} from 'lucide-react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { getDashboardMetrics, getPredictions, getThreats, getIncidents } from '../lib/api';
import { DashboardMetrics, Prediction, Threat, Incident } from '../lib/types';

const COLORS = ['#00ff88', '#ffaa00', '#ff3366', '#a855f7'];

function Dashboard() {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [threats, setThreats] = useState<Threat[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [metricsData, predictionsData, threatsData, incidentsData] = await Promise.all([
        getDashboardMetrics(),
        getPredictions(),
        getThreats(),
        getIncidents()
      ]);
      setMetrics(metricsData);
      setPredictions(predictionsData);
      setThreats(threatsData);
      setIncidents(incidentsData);
    } catch (error) {
      console.error('Error loading dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin w-12 h-12 border-4 border-cyber-cyan border-t-transparent rounded-full" />
      </div>
    );
  }

  // Sample health trend data
  const healthTrendData = [
    { time: '00:00', health: 96 },
    { time: '04:00', health: 94 },
    { time: '08:00', health: 92 },
    { time: '12:00', health: 89 },
    { time: '16:00', health: 91 },
    { time: '20:00', health: 94 },
    { time: '24:00', health: metrics?.network_health_score || 92 }
  ];

  // Status distribution data
  const statusData = [
    { name: 'Healthy', value: metrics?.total_nodes ? metrics.total_nodes - (metrics.critical_nodes + metrics.warning_nodes) : 50 },
    { name: 'Warning', value: metrics?.warning_nodes || 5 },
    { name: 'Critical', value: metrics?.critical_nodes || 2 }
  ];

  const kpis = [
    {
      label: 'Network Health',
      value: metrics?.network_health_score || 0,
      unit: '%',
      icon: Activity,
      color: 'cyan',
      status: (metrics?.network_health_score || 0) > 80 ? 'healthy' : (metrics?.network_health_score || 0) > 50 ? 'warning' : 'critical'
    },
    {
      label: 'Risk Score',
      value: metrics?.risk_score || 0,
      unit: '',
      icon: Shield,
      color: 'magenta',
      status: (metrics?.risk_score || 0) < 30 ? 'healthy' : (metrics?.risk_score || 0) < 60 ? 'warning' : 'critical'
    },
    {
      label: 'Predicted Failures',
      value: predictions.length,
      unit: '',
      icon: TrendingUp,
      color: 'amber',
      status: predictions.length < 3 ? 'healthy' : predictions.length < 6 ? 'warning' : 'critical'
    },
    {
      label: 'Active Threats',
      value: threats.length,
      unit: '',
      icon: AlertTriangle,
      color: 'red',
      status: threats.length === 0 ? 'healthy' : threats.length < 3 ? 'warning' : 'critical'
    },
    {
      label: 'Availability',
      value: metrics?.availability || 0,
      unit: '%',
      icon: CheckCircle,
      color: 'green',
      status: (metrics?.availability || 0) > 99 ? 'healthy' : 'warning'
    },
    {
      label: 'SLA Compliance',
      value: metrics?.sla_compliance || 0,
      unit: '%',
      icon: Server,
      color: 'purple',
      status: (metrics?.sla_compliance || 0) > 95 ? 'healthy' : 'warning'
    }
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Executive Command Center</h1>
          <p className="text-gray-400 mt-1">Real-time MPLS network operations overview</p>
        </div>
        <div className="flex items-center gap-2 px-4 py-2 glass rounded-lg">
          <div className="w-2 h-2 rounded-full bg-cyber-green animate-pulse" />
          <span className="text-sm text-cyber-green font-mono">SYSTEM ONLINE</span>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {kpis.map((kpi, index) => {
          const Icon = kpi.icon;
          const colorMap = {
            cyan: 'text-cyber-cyan border-cyber-cyan/30',
            magenta: 'text-cyber-magenta border-cyber-magenta/30',
            amber: 'text-cyber-amber border-cyber-amber/30',
            red: 'text-cyber-red border-cyber-red/30',
            green: 'text-cyber-green border-cyber-green/30',
            purple: 'text-cyber-purple border-cyber-purple/30'
          };
          const statusColors = {
            healthy: 'status-healthy',
            warning: 'status-warning',
            critical: 'status-critical'
          };

          return (
            <motion.div
              key={kpi.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className={`glass-card p-4 rounded-xl border ${colorMap[kpi.color as keyof typeof colorMap]}`}
            >
              <div className="flex items-center justify-between mb-2">
                <Icon className={`w-5 h-5 ${colorMap[kpi.color as keyof typeof colorMap].split(' ')[0]}`} />
                <span className={`text-xs font-mono ${statusColors[kpi.status as keyof typeof statusColors]}`}>
                  {kpi.status.toUpperCase()}
                </span>
              </div>
              <div className={`text-2xl font-bold font-mono ${colorMap[kpi.color as keyof typeof colorMap].split(' ')[0]}`}>
                {kpi.value}{kpi.unit}
              </div>
              <div className="text-xs text-gray-400 mt-1">{kpi.label}</div>
            </motion.div>
          );
        })}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Health Trend */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="lg:col-span-2 glass-card p-6 rounded-xl"
        >
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Network Health Trend (24h)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={healthTrendData}>
                <defs>
                  <linearGradient id="healthGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00f0ff" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#00f0ff" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
                <XAxis dataKey="time" stroke="#6b7280" fontSize={12} />
                <YAxis stroke="#6b7280" fontSize={12} domain={[80, 100]} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
                  labelStyle={{ color: '#9ca3af' }}
                />
                <Area
                  type="monotone"
                  dataKey="health"
                  stroke="#00f0ff"
                  strokeWidth={2}
                  fill="url(#healthGradient)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Node Status Distribution */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="glass-card p-6 rounded-xl"
        >
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Node Status Distribution</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={statusData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {statusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center gap-4 mt-2">
            {statusData.map((entry, index) => (
              <div key={entry.name} className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full" style={{ backgroundColor: COLORS[index] }} />
                <span className="text-xs text-gray-400">{entry.name}</span>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Bottom Row - Active Items */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Critical Predictions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="w-5 h-5 text-cyber-amber" />
            <h3 className="text-lg font-semibold text-white font-mono">Critical Predictions</h3>
          </div>
          <div className="space-y-3">
            {predictions.slice(0, 4).map((pred) => (
              <div key={pred.id} className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                <div>
                  <p className="text-sm text-white">{pred.node?.name || `Node ${pred.node_id}`}</p>
                  <p className="text-xs text-gray-400">{pred.type.replace('_', ' ')}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-bold text-cyber-amber">{(pred.probability * 100).toFixed(0)}%</p>
                  {pred.eta_minutes && (
                    <p className="text-xs text-gray-400">{pred.eta_minutes} min</p>
                  )}
                </div>
              </div>
            ))}
            {predictions.length === 0 && (
              <p className="text-sm text-gray-500 text-center py-4">No active predictions</p>
            )}
          </div>
        </motion.div>

        {/* Active Threats */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle className="w-5 h-5 text-cyber-red" />
            <h3 className="text-lg font-semibold text-white font-mono">Active Threats</h3>
          </div>
          <div className="space-y-3">
            {threats.slice(0, 4).map((threat) => (
              <div key={threat.id} className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                <div>
                  <p className="text-sm text-white">{threat.title}</p>
                  <p className="text-xs text-gray-400">{threat.type.replace('_', ' ')}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-bold text-cyber-red">Risk: {threat.score}</p>
                </div>
              </div>
            ))}
            {threats.length === 0 && (
              <p className="text-sm text-gray-500 text-center py-4">No active threats</p>
            )}
          </div>
        </motion.div>

        {/* Active Incidents */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center gap-2 mb-4">
            <XCircle className="w-5 h-5 text-cyber-magenta" />
            <h3 className="text-lg font-semibold text-white font-mono">Active Incidents</h3>
          </div>
          <div className="space-y-3">
            {incidents.slice(0, 4).map((incident) => (
              <div key={incident.id} className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                <div>
                  <p className="text-sm text-white">{incident.title}</p>
                  <p className="text-xs text-gray-400">{incident.type}</p>
                </div>
                <span className={`px-2 py-1 text-xs rounded ${
                  incident.severity === 'critical' ? 'bg-cyber-red/20 text-cyber-red' :
                  incident.severity === 'warning' ? 'bg-cyber-amber/20 text-cyber-amber' :
                  'bg-cyber-cyan/20 text-cyber-cyan'
                }`}>
                  {incident.severity.toUpperCase()}
                </span>
              </div>
            ))}
            {incidents.length === 0 && (
              <p className="text-sm text-gray-500 text-center py-4">No active incidents</p>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
}

export default Dashboard;