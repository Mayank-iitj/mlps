import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, AlertTriangle, Clock, Target, Zap } from 'lucide-react';
import { getPredictions, getCriticalPredictions, getNodes } from '../lib/api';
import { Prediction, Node } from '../lib/types';

function Predictions() {
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [criticalPredictions, setCriticalPredictions] = useState<any[]>([]);
  const [nodes, setNodes] = useState<Node[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedPrediction, setSelectedPrediction] = useState<Prediction | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [preds, critical, nodeData] = await Promise.all([
        getPredictions(),
        getCriticalPredictions(),
        getNodes()
      ]);
      setPredictions(preds);
      setCriticalPredictions(critical);
      setNodes(nodeData);
    } catch (error) {
      console.error('Error loading predictions:', error);
    } finally {
      setLoading(false);
    }
  };

  const getNodeById = (id: number) => nodes.find(n => n.id === id);

  const getSeverityColor = (probability: number) => {
    if (probability >= 0.8) return 'text-cyber-red';
    if (probability >= 0.6) return 'text-cyber-amber';
    return 'text-cyber-cyan';
  };

  const getSeverityBg = (probability: number) => {
    if (probability >= 0.8) return 'bg-cyber-red/20 border-cyber-red/30';
    if (probability >= 0.6) return 'bg-cyber-amber/20 border-cyber-amber/30';
    return 'bg-cyber-cyan/20 border-cyber-cyan/30';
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
        <TrendingUp className="w-8 h-8 text-cyber-amber" />
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Predictive Failure Engine</h1>
          <p className="text-gray-400">ML-powered failure predictions and analytics</p>
        </div>
      </div>

      {/* Critical Predictions Alert */}
      {criticalPredictions.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="p-6 bg-cyber-red/10 border border-cyber-red/30 rounded-xl"
        >
          <div className="flex items-center gap-3 mb-4">
            <AlertTriangle className="w-6 h-6 text-cyber-red" />
            <h2 className="text-lg font-bold text-cyber-red font-mono">
              CRITICAL: {criticalPredictions.length} Active Failure Predictions
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {criticalPredictions.map((pred) => (
              <div
                key={pred.id}
                onClick={() => setSelectedPrediction(predictions.find(p => p.id === pred.id) || null)}
                className="p-4 bg-white/5 rounded-lg cursor-pointer hover:bg-white/10 transition-colors"
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-gray-400">{pred.node_name}</span>
                  <span className={`text-lg font-bold ${getSeverityColor(pred.probability)}`}>
                    {(pred.probability * 100).toFixed(0)}%
                  </span>
                </div>
                <p className="text-xs text-gray-500">{pred.type.replace('_', ' ')}</p>
                <p className="text-xs text-cyber-amber mt-2">
                  ETA: {pred.eta_minutes} min
                </p>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {/* All Predictions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Prediction List */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">All Predictions</h3>
          <div className="space-y-3 max-h-[500px] overflow-y-auto">
            {predictions.map((pred) => {
              const node = getNodeById(pred.node_id);
              return (
                <motion.div
                  key={pred.id}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  onClick={() => setSelectedPrediction(pred)}
                  className={`p-4 rounded-lg border cursor-pointer transition-all hover:scale-[1.02] ${getSeverityBg(pred.probability)}`}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-semibold text-white">{node?.name || `Node ${pred.node_id}`}</p>
                      <p className="text-xs text-gray-400 capitalize">{pred.type.replace('_', ' ')}</p>
                    </div>
                    <div className="text-right">
                      <p className={`text-xl font-bold ${getSeverityColor(pred.probability)}`}>
                        {(pred.probability * 100).toFixed(0)}%
                      </p>
                      <p className="text-xs text-gray-500">Confidence: {(pred.confidence * 100).toFixed(0)}%</p>
                    </div>
                  </div>
                  {pred.eta_minutes && (
                    <div className="mt-2 pt-2 border-t border-white/10 flex items-center gap-2 text-xs text-gray-400">
                      <Clock className="w-3 h-3" />
                      Expected in {pred.eta_minutes} minutes
                    </div>
                  )}
                </motion.div>
              );
            })}
            {predictions.length === 0 && (
              <p className="text-center text-gray-500 py-8">No active predictions</p>
            )}
          </div>
        </div>

        {/* Prediction Details */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Prediction Details</h3>
          {selectedPrediction ? (
            <div className="space-y-4">
              <div className="p-4 bg-white/5 rounded-lg">
                <h4 className="text-lg font-bold text-cyber-cyan mb-2">
                  {getNodeById(selectedPrediction.node_id)?.name || `Node ${selectedPrediction.node_id}`}
                </h4>
                <p className="text-sm text-gray-400 capitalize">
                  {selectedPrediction.type.replace('_', ' ')}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-white/5 rounded-lg">
                  <div className="flex items-center gap-2 mb-1">
                    <Target className="w-4 h-4 text-cyber-amber" />
                    <span className="text-xs text-gray-400">Probability</span>
                  </div>
                  <p className={`text-2xl font-bold ${getSeverityColor(selectedPrediction.probability)}`}>
                    {(selectedPrediction.probability * 100).toFixed(1)}%
                  </p>
                </div>
                <div className="p-4 bg-white/5 rounded-lg">
                  <div className="flex items-center gap-2 mb-1">
                    <Zap className="w-4 h-4 text-cyber-green" />
                    <span className="text-xs text-gray-400">Confidence</span>
                  </div>
                  <p className="text-2xl font-bold text-cyber-green">
                    {(selectedPrediction.confidence * 100).toFixed(1)}%
                  </p>
                </div>
              </div>

              {selectedPrediction.eta_minutes && (
                <div className="p-4 bg-white/5 rounded-lg">
                  <div className="flex items-center gap-2 mb-1">
                    <Clock className="w-4 h-4 text-cyber-magenta" />
                    <span className="text-xs text-gray-400">Time to Failure</span>
                  </div>
                  <p className="text-2xl font-bold text-cyber-magenta">
                    {selectedPrediction.eta_minutes} minutes
                  </p>
                </div>
              )}

              {selectedPrediction.impact_description && (
                <div className="p-4 bg-white/5 rounded-lg">
                  <span className="text-xs text-gray-400">Business Impact</span>
                  <p className="text-sm text-white mt-1">{selectedPrediction.impact_description}</p>
                </div>
              )}

              <div className="pt-4 border-t border-white/10">
                <button className="w-full py-3 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-colors">
                  View Impact Analysis
                </button>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-gray-500">
              <TrendingUp className="w-12 h-12 mb-4 opacity-50" />
              <p>Select a prediction to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Predictions;