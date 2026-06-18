import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Shield, AlertTriangle, Activity, Lock, Eye, XCircle, CheckCircle } from 'lucide-react';
import { getThreats, getSecurityScore, getAttackGraph } from '../lib/api';
import { Threat, SecurityScore } from '../lib/types';

function Security() {
  const [threats, setThreats] = useState<Threat[]>([]);
  const [score, setScore] = useState<SecurityScore | null>(null);
  const [attackGraph, setAttackGraph] = useState<{ nodes: any[]; edges: any[] }>({ nodes: [], edges: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [threatsData, scoreData, graphData] = await Promise.all([
        getThreats(),
        getSecurityScore(),
        getAttackGraph()
      ]);
      setThreats(threatsData);
      setScore(scoreData);
      setAttackGraph(graphData);
    } catch (error) {
      console.error('Error loading security data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getThreatSeverity = (threatScore: number) => {
    if (threatScore >= 80) return { color: 'text-cyber-red', bg: 'bg-cyber-red/20', label: 'Critical' };
    if (threatScore >= 60) return { color: 'text-cyber-amber', bg: 'bg-cyber-amber/20', label: 'High' };
    if (threatScore >= 40) return { color: 'text-cyber-cyan', bg: 'bg-cyber-cyan/20', label: 'Medium' };
    return { color: 'text-gray-400', bg: 'bg-gray-400/20', label: 'Low' };
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin w-12 h-12 border-4 border-cyber-cyan border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <Shield className="w-8 h-8 text-cyber-magenta" />
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Security Intelligence</h1>
          <p className="text-gray-400">Network threat detection and attack analysis</p>
        </div>
      </div>

      {/* Security Score Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center justify-between mb-4">
            <Shield className="w-8 h-8 text-cyber-green" />
            <span className={`text-xs font-mono px-2 py-1 rounded ${
              score?.risk_level === 'low' ? 'bg-cyber-green/20 text-cyber-green' :
              score?.risk_level === 'medium' ? 'bg-cyber-amber/20 text-cyber-amber' :
              'bg-cyber-red/20 text-cyber-red'
            }`}>
              {score?.risk_level?.toUpperCase() || 'UNKNOWN'}
            </span>
          </div>
          <p className="text-4xl font-bold text-white font-mono">{score?.score || 0}</p>
          <p className="text-sm text-gray-400 mt-1">Security Score</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center justify-between mb-4">
            <AlertTriangle className="w-8 h-8 text-cyber-red" />
          </div>
          <p className="text-4xl font-bold text-cyber-red font-mono">{score?.active_threats || 0}</p>
          <p className="text-sm text-gray-400 mt-1">Active Threats</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center justify-between mb-4">
            <Eye className="w-8 h-8 text-cyber-cyan" />
          </div>
          <p className="text-4xl font-bold text-cyber-cyan font-mono">
            {score?.threats_by_type ? Object.keys(score.threats_by_type).length : 0}
          </p>
          <p className="text-sm text-gray-400 mt-1">Threat Types</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="glass-card p-6 rounded-xl"
        >
          <div className="flex items-center justify-between mb-4">
            <Activity className="w-8 h-8 text-cyber-purple" />
          </div>
          <p className="text-4xl font-bold text-cyber-purple font-mono">24/7</p>
          <p className="text-sm text-gray-400 mt-1">Monitoring Status</p>
        </motion.div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Active Threats */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Active Threats</h3>
          <div className="space-y-3">
            {threats.map((threat, index) => {
              const severity = getThreatSeverity(threat.score);
              return (
                <motion.div
                  key={threat.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className={`p-4 rounded-lg border ${severity.bg} border-white/10`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start gap-3">
                      <div className={`p-2 rounded-lg ${severity.bg}`}>
                        <AlertTriangle className={`w-4 h-4 ${severity.color}`} />
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">{threat.title}</p>
                        <p className="text-xs text-gray-400 mt-1 capitalize">{threat.type.replace('_', ' ')}</p>
                        {threat.description && (
                          <p className="text-xs text-gray-500 mt-2">{threat.description}</p>
                        )}
                      </div>
                    </div>
                    <div className="text-right">
                      <p className={`text-lg font-bold ${severity.color}`}>{threat.score}</p>
                      <p className="text-xs text-gray-500">Risk Score</p>
                    </div>
                  </div>
                  {threat.mitigation && (
                    <div className="mt-3 pt-3 border-t border-white/10">
                      <p className="text-xs text-cyber-green">
                        <Lock className="w-3 h-3 inline mr-1" />
                        {threat.mitigation}
                      </p>
                    </div>
                  )}
                </motion.div>
              );
            })}
            {threats.length === 0 && (
              <div className="flex flex-col items-center py-8 text-gray-500">
                <CheckCircle className="w-12 h-12 text-cyber-green mb-4" />
                <p>No active threats detected</p>
              </div>
            )}
          </div>
        </div>

        {/* Attack Graph */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Attack Graph</h3>
          <div className="space-y-4">
            {attackGraph.nodes.length > 0 ? (
              <div className="relative h-64">
                {/* Simplified visualization */}
                <div className="flex items-center justify-center h-full">
                  <div className="flex gap-4 flex-wrap justify-center">
                    {attackGraph.nodes.map((node, i) => (
                      <motion.div
                        key={node.id}
                        initial={{ opacity: 0, scale: 0 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: i * 0.1 }}
                        className={`px-4 py-2 rounded-lg text-sm ${
                          node.type === 'threat'
                            ? 'bg-cyber-red/20 border border-cyber-red/30 text-cyber-red'
                            : 'bg-cyber-cyan/20 border border-cyber-cyan/30 text-cyber-cyan'
                        }`}
                      >
                        {node.label}
                      </motion.div>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center py-8 text-gray-500">
                <Shield className="w-12 h-12 text-cyber-green mb-4" />
                <p>Attack graph is clear</p>
              </div>
            )}

            {/* Threat Statistics */}
            <div className="grid grid-cols-2 gap-4 pt-4 border-t border-white/10">
              {score?.threats_by_type && Object.entries(score.threats_by_type).map(([type, count]) => (
                <div key={type} className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                  <span className="text-xs text-gray-400 capitalize">{type.replace('_', ' ')}</span>
                  <span className="text-sm text-cyber-cyan font-mono">{count as number}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Security;