import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Clock, Play, AlertTriangle, MapPin, Route, RotateCcw, Wifi, Server, Cable, TrendingUp } from 'lucide-react';
import { runSimulation, getSimulationScenarios, getSimulationTimeModes } from '../lib/api';
import { SimulationResult } from '../lib/types';

function Simulation() {
  const [selectedMode, setSelectedMode] = useState<string>('+1h');
  const [selectedScenario, setSelectedScenario] = useState<string>('traffic_spike');
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [scenarios, setScenarios] = useState<{ id: string; description: string }[]>([]);
  const [timeModes, setTimeModes] = useState<{ id: string; minutes: number }[]>([]);

  useEffect(() => {
    loadOptions();
  }, []);

  const loadOptions = async () => {
    try {
      const [scenariosData, modesData] = await Promise.all([
        getSimulationScenarios(),
        getSimulationTimeModes()
      ]);
      setScenarios(scenariosData);
      setTimeModes(modesData);
    } catch (error) {
      console.error('Error loading simulation options:', error);
    }
  };

  const runSimulationHandler = async () => {
    setLoading(true);
    try {
      const data = await runSimulation(selectedMode, selectedScenario);
      setResult(data);
    } catch (error) {
      console.error('Error running simulation:', error);
    } finally {
      setLoading(false);
    }
  };

  const getScenarioIcon = (scenario: string) => {
    switch (scenario) {
      case 'traffic_spike': return <TrendingUp className="w-5 h-5 text-cyber-amber" />;
      case 'router_failure': return <Server className="w-5 h-5 text-cyber-red" />;
      case 'fiber_cut': return <Cable className="w-5 h-5 text-cyber-magenta" />;
      case 'link_congestion': return <Wifi className="w-5 h-5 text-cyber-cyan" />;
      default: return <AlertTriangle className="w-5 h-5 text-cyber-amber" />;
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <Clock className="w-8 h-8 text-cyber-purple" />
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Network Time Machine</h1>
          <p className="text-gray-400">Simulate future network states and scenarios</p>
        </div>
      </div>

      {/* Controls */}
      <div className="glass-card p-6 rounded-xl">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Time Mode Selection */}
          <div>
            <h3 className="text-sm font-semibold text-white mb-3 font-mono">Time Jump</h3>
            <div className="grid grid-cols-3 gap-2">
              {timeModes.map((mode) => (
                <button
                  key={mode.id}
                  onClick={() => setSelectedMode(mode.id)}
                  className={`py-3 px-4 rounded-lg font-mono text-sm transition-all ${
                    selectedMode === mode.id
                      ? 'bg-cyber-cyan/20 text-cyber-cyan border border-cyber-cyan/50 glow-cyan'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:border-white/20'
                  }`}
                >
                  {mode.id}
                </button>
              ))}
            </div>
          </div>

          {/* Scenario Selection */}
          <div>
            <h3 className="text-sm font-semibold text-white mb-3 font-mono">Scenario</h3>
            <div className="space-y-2">
              {scenarios.map((scenario) => (
                <button
                  key={scenario.id}
                  onClick={() => setSelectedScenario(scenario.id)}
                  className={`w-full p-3 rounded-lg flex items-center gap-3 transition-all ${
                    selectedScenario === scenario.id
                      ? 'bg-cyber-purple/20 text-white border border-cyber-purple/50'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:border-white/20'
                  }`}
                >
                  {getScenarioIcon(scenario.id)}
                  <div className="text-left">
                    <p className="text-sm font-semibold">{scenario.id.replace('_', ' ')}</p>
                    <p className="text-xs text-gray-500">{scenario.description}</p>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Run Button */}
        <div className="mt-6 pt-6 border-t border-white/10">
          <button
            onClick={runSimulationHandler}
            disabled={loading}
            className="w-full py-4 bg-gradient-to-r from-cyber-cyan to-cyber-purple text-white rounded-lg font-semibold transition-all hover:opacity-90 disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {loading ? (
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <Play className="w-5 h-5" />
            )}
            Run Simulation
          </button>
        </div>
      </div>

      {/* Results */}
      {result && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          {/* Impact Summary */}
          <div className="glass-card p-6 rounded-xl">
            <h3 className="text-lg font-semibold text-white mb-4 font-mono">Simulation Results</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 bg-white/5 rounded-lg">
                <span className="text-xs text-gray-400">Recovery Time</span>
                <p className="text-2xl font-bold text-cyber-cyan font-mono">
                  {result.recovery_time_minutes} min
                </p>
              </div>
              <div className="p-4 bg-white/5 rounded-lg">
                <span className="text-xs text-gray-400">Affected Sites</span>
                <p className="text-2xl font-bold text-cyber-amber font-mono">
                  {result.affected_sites.length}
                </p>
              </div>
              <div className="p-4 bg-white/5 rounded-lg">
                <span className="text-xs text-gray-400">Alternative Routes</span>
                <p className="text-2xl font-bold text-cyber-green font-mono">
                  {result.alternative_routes.length}
                </p>
              </div>
            </div>
          </div>

          {/* Predicted Impact */}
          <div className="glass-card p-6 rounded-xl">
            <h3 className="text-lg font-semibold text-white mb-4 font-mono">Predicted Impact</h3>
            <div className="p-4 bg-white/5 rounded-lg">
              <div className="flex items-center gap-2 mb-4">
                <span className={`px-2 py-1 text-xs font-mono rounded ${
                  result.predicted_impact.severity === 'high' ? 'bg-cyber-red/20 text-cyber-red' :
                  result.predicted_impact.severity === 'medium' ? 'bg-cyber-amber/20 text-cyber-amber' :
                  'bg-cyber-green/20 text-cyber-green'
                }`}>
                  {result.predicted_impact.severity.toUpperCase()} SEVERITY
                </span>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(result.predicted_impact.predicted_effects).map(([key, value]) => (
                  <div key={key}>
                    <span className="text-xs text-gray-500 capitalize">{key.replace('_', ' ')}</span>
                    <p className="text-sm text-white">{String(value)}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Affected Sites */}
          <div className="glass-card p-6 rounded-xl">
            <h3 className="text-lg font-semibold text-white mb-4 font-mono">Affected Sites</h3>
            <div className="flex flex-wrap gap-2">
              {result.affected_sites.map((site, i) => (
                <motion.div
                  key={site}
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: i * 0.1 }}
                  className="flex items-center gap-2 px-4 py-2 bg-cyber-red/20 border border-cyber-red/30 rounded-lg"
                >
                  <MapPin className="w-4 h-4 text-cyber-red" />
                  <span className="text-sm text-white">{site}</span>
                </motion.div>
              ))}
              {result.affected_sites.length === 0 && (
                <p className="text-gray-500">No sites affected</p>
              )}
            </div>
          </div>

          {/* Alternative Routes */}
          <div className="glass-card p-6 rounded-xl">
            <h3 className="text-lg font-semibold text-white mb-4 font-mono">Alternative Routes</h3>
            <div className="space-y-3">
              {result.alternative_routes.map((route, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  className="p-4 bg-cyber-green/10 border border-cyber-green/30 rounded-lg"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Route className="w-5 h-5 text-cyber-green" />
                      <div>
                        <p className="text-sm font-semibold text-white">
                          {route.from} → {route.to}
                        </p>
                        <p className="text-xs text-gray-400">{route.path}</p>
                      </div>
                    </div>
                    <span className="text-sm text-cyber-cyan font-mono">{route.latency}</span>
                  </div>
                </motion.div>
              ))}
              {result.alternative_routes.length === 0 && (
                <p className="text-gray-500">No alternative routes available</p>
              )}
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}

export default Simulation;