import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Zap, CheckCircle, AlertTriangle, ArrowRight, Shield, TrendingUp, Clock } from 'lucide-react';
import { getPrioritizedRecommendations } from '../lib/api';

interface Recommendation {
  id: number;
  priority: number;
  action: string;
  description: string;
  confidence: number;
  expected_improvement: number;
  risk_level: string;
}

function Recovery() {
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedRec, setSelectedRec] = useState<Recommendation | null>(null);

  useEffect(() => {
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    try {
      const data = await getPrioritizedRecommendations();
      setRecommendations(data);
    } catch (error) {
      console.error('Error loading recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return 'text-cyber-green bg-cyber-green/20';
      case 'medium': return 'text-cyber-amber bg-cyber-amber/20';
      case 'high': return 'text-cyber-red bg-cyber-red/20';
      default: return 'text-gray-400 bg-gray-400/20';
    }
  };

  const getConfidenceColor = (conf: number) => {
    if (conf >= 0.9) return 'text-cyber-green';
    if (conf >= 0.7) return 'text-cyber-cyan';
    return 'text-cyber-amber';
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
        <Zap className="w-8 h-8 text-cyber-green" />
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Automated Recovery Advisor</h1>
          <p className="text-gray-400">AI-generated remediation recommendations</p>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-4 rounded-xl flex items-center gap-4"
        >
          <div className="p-3 bg-cyber-green/20 rounded-lg">
            <Zap className="w-6 h-6 text-cyber-green" />
          </div>
          <div>
            <p className="text-2xl font-bold text-white font-mono">{recommendations.length}</p>
            <p className="text-xs text-gray-400">Active Recommendations</p>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-card p-4 rounded-xl flex items-center gap-4"
        >
          <div className="p-3 bg-cyber-cyan/20 rounded-lg">
            <TrendingUp className="w-6 h-6 text-cyber-cyan" />
          </div>
          <div>
            <p className="text-2xl font-bold text-white font-mono">
              {recommendations.length > 0
                ? Math.round(recommendations.reduce((acc, r) => acc + (r.expected_improvement || 0), 0) / recommendations.length)
                : 0}%
            </p>
            <p className="text-xs text-gray-400">Avg. Expected Improvement</p>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-card p-4 rounded-xl flex items-center gap-4"
        >
          <div className="p-3 bg-cyber-amber/20 rounded-lg">
            <Shield className="w-6 h-6 text-cyber-amber" />
          </div>
          <div>
            <p className="text-2xl font-bold text-white font-mono">
              {recommendations.filter(r => r.risk_level === 'low').length}
            </p>
            <p className="text-xs text-gray-400">Low Risk Actions</p>
          </div>
        </motion.div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recommendations List */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Prioritized Actions</h3>
          <div className="space-y-3">
            {recommendations.map((rec, index) => (
              <motion.div
                key={rec.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                onClick={() => setSelectedRec(rec)}
                className={`p-4 rounded-lg border cursor-pointer transition-all hover:scale-[1.02] ${
                  selectedRec?.id === rec.id
                    ? 'bg-cyber-green/20 border-cyber-green/50'
                    : 'bg-white/5 border-white/10 hover:border-white/20'
                }`}
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 rounded-full bg-cyber-cyan/20 text-cyber-cyan text-xs font-bold flex items-center justify-center">
                      {rec.priority}
                    </span>
                    <span className="text-sm font-semibold text-white">{rec.action}</span>
                  </div>
                  <span className={`text-xs font-mono px-2 py-1 rounded ${getRiskColor(rec.risk_level)}`}>
                    {rec.risk_level?.toUpperCase()}
                  </span>
                </div>
                <p className="text-xs text-gray-400 mt-2">{rec.description}</p>
                <div className="mt-3 pt-3 border-t border-white/10 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Clock className="w-3 h-3 text-gray-500" />
                    <span className={`text-sm font-mono ${getConfidenceColor(rec.confidence)}`}>
                      {(rec.confidence * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  {rec.expected_improvement && (
                    <span className="text-sm text-cyber-green font-mono">
                      +{rec.expected_improvement}%
                    </span>
                  )}
                </div>
              </motion.div>
            ))}
            {recommendations.length === 0 && (
              <div className="flex flex-col items-center py-8 text-gray-500">
                <CheckCircle className="w-12 h-12 text-cyber-green mb-4" />
                <p>No recommendations needed</p>
              </div>
            )}
          </div>
        </div>

        {/* Selected Recommendation Details */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Action Details</h3>
          {selectedRec ? (
            <div className="space-y-4">
              <div className="p-4 bg-white/5 rounded-lg">
                <h4 className="text-xl font-bold text-cyber-green mb-2">{selectedRec.action}</h4>
                <p className="text-sm text-gray-400">{selectedRec.description}</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-white/5 rounded-lg">
                  <span className="text-xs text-gray-400">Confidence</span>
                  <p className={`text-2xl font-bold ${getConfidenceColor(selectedRec.confidence)}`}>
                    {(selectedRec.confidence * 100).toFixed(0)}%
                  </p>
                </div>
                <div className="p-4 bg-white/5 rounded-lg">
                  <span className="text-xs text-gray-400">Expected Improvement</span>
                  <p className="text-2xl font-bold text-cyber-green">
                    +{selectedRec.expected_improvement}%
                  </p>
                </div>
              </div>

              <div className="p-4 bg-white/5 rounded-lg">
                <span className="text-xs text-gray-400">Risk Level</span>
                <div className="flex items-center gap-2 mt-2">
                  <AlertTriangle className={`w-5 h-5 ${
                    selectedRec.risk_level === 'low' ? 'text-cyber-green' :
                    selectedRec.risk_level === 'medium' ? 'text-cyber-amber' : 'text-cyber-red'
                  }`} />
                  <span className={`font-semibold ${
                    selectedRec.risk_level === 'low' ? 'text-cyber-green' :
                    selectedRec.risk_level === 'medium' ? 'text-cyber-amber' : 'text-cyber-red'
                  }`}>
                    {selectedRec.risk_level?.toUpperCase()} RISK
                  </span>
                </div>
              </div>

              <button className="w-full py-4 bg-cyber-green/20 hover:bg-cyber-green/30 text-cyber-green rounded-lg font-semibold transition-colors flex items-center justify-center gap-2">
                <Zap className="w-5 h-5" />
                Execute Action
                <ArrowRight className="w-5 h-5" />
              </button>

              <button className="w-full py-3 bg-white/5 hover:bg-white/10 text-gray-300 rounded-lg transition-colors">
                Schedule for Later
              </button>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-gray-500">
              <Zap className="w-12 h-12 mb-4 opacity-50" />
              <p>Select a recommendation to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Recovery;