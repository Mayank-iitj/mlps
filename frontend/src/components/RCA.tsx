import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, Search, Activity, Clock, Zap, CheckCircle } from 'lucide-react';
import { getIncidents, analyzeIncident } from '../lib/api';
import { Incident, RCAAnalysis } from '../lib/types';

function RCA() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [analysis, setAnalysis] = useState<RCAAnalysis | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadIncidents();
  }, []);

  const loadIncidents = async () => {
    try {
      const data = await getIncidents();
      setIncidents(data);
    } catch (error) {
      console.error('Error loading incidents:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleIncidentClick = async (incident: Incident) => {
    setSelectedIncident(incident);
    try {
      const analysisData = await analyzeIncident(incident.id);
      setAnalysis(analysisData);
    } catch (error) {
      console.error('Error analyzing incident:', error);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'text-cyber-red bg-cyber-red/20';
      case 'warning': return 'text-cyber-amber bg-cyber-amber/20';
      case 'emergency': return 'text-cyber-magenta bg-cyber-magenta/20';
      default: return 'text-cyber-cyan bg-cyber-cyan/20';
    }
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
        <Search className="w-8 h-8 text-cyber-purple" />
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Root Cause Analysis</h1>
          <p className="text-gray-400">Automated incident investigation and diagnosis</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Incidents List */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Active Incidents</h3>
          <div className="space-y-3 max-h-[600px] overflow-y-auto">
            {incidents.map((incident, index) => (
              <motion.div
                key={incident.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.05 }}
                onClick={() => handleIncidentClick(incident)}
                className={`p-4 rounded-lg border cursor-pointer transition-all hover:scale-[1.02] ${
                  selectedIncident?.id === incident.id
                    ? 'bg-cyber-cyan/20 border-cyber-cyan/50'
                    : 'bg-white/5 border-white/10 hover:border-white/20'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className={`text-xs font-mono px-2 py-1 rounded ${getSeverityColor(incident.severity)}`}>
                    {incident.severity.toUpperCase()}
                  </span>
                  <span className={`text-xs px-2 py-1 rounded ${
                    incident.status === 'open' ? 'bg-cyber-red/20 text-cyber-red' :
                    'bg-cyber-green/20 text-cyber-green'
                  }`}>
                    {incident.status.toUpperCase()}
                  </span>
                </div>
                <p className="text-sm font-semibold text-white">{incident.title}</p>
                <p className="text-xs text-gray-500 mt-1">{incident.type}</p>
                {incident.description && (
                  <p className="text-xs text-gray-400 mt-2 line-clamp-2">{incident.description}</p>
                )}
              </motion.div>
            ))}
            {incidents.length === 0 && (
              <div className="flex flex-col items-center py-8 text-gray-500">
                <CheckCircle className="w-12 h-12 text-cyber-green mb-4" />
                <p>No active incidents</p>
              </div>
            )}
          </div>
        </div>

        {/* Analysis Panel */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Incident Analysis</h3>
          {selectedIncident && analysis ? (
            <div className="space-y-4">
              {/* Incident Info */}
              <div className="p-4 bg-white/5 rounded-lg">
                <h4 className="text-xl font-bold text-cyber-cyan mb-2">{analysis.incident.title}</h4>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>
                    <span className="text-gray-500">Type:</span>
                    <span className="ml-2 text-white">{analysis.incident.type}</span>
                  </div>
                  <div>
                    <span className="text-gray-500">Severity:</span>
                    <span className={`ml-2 font-semibold ${
                      analysis.incident.severity === 'critical' ? 'text-cyber-red' :
                      analysis.incident.severity === 'warning' ? 'text-cyber-amber' : 'text-cyber-cyan'
                    }`}>
                      {analysis.incident.severity.toUpperCase()}
                    </span>
                  </div>
                </div>
              </div>

              {/* Root Cause */}
              <div className="p-4 bg-cyber-red/10 border border-cyber-red/30 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <AlertTriangle className="w-5 h-5 text-cyber-red" />
                  <h5 className="font-semibold text-cyber-red">Root Cause</h5>
                </div>
                <p className="text-sm text-gray-300">{analysis.root_cause}</p>
              </div>

              {/* Reason */}
              <div className="p-4 bg-white/5 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Activity className="w-5 h-5 text-cyber-cyan" />
                  <h5 className="font-semibold text-cyber-cyan">Analysis</h5>
                </div>
                <p className="text-sm text-gray-300">{analysis.reason}</p>
              </div>

              {/* Impact */}
              <div className="p-4 bg-white/5 rounded-lg">
                <h5 className="font-semibold text-white mb-3">Impact Assessment</h5>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Affected Node:</span>
                    <span className="text-white">{analysis.impact.affected_node}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Location:</span>
                    <span className="text-white">{analysis.impact.location}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Business Impact:</span>
                    <span className={analysis.impact.business_impact === 'High' ? 'text-cyber-red' : 'text-cyber-amber'}>
                      {analysis.impact.business_impact}
                    </span>
                  </div>
                </div>
                {analysis.impact.services_affected && (
                  <div className="mt-3 pt-3 border-t border-white/10">
                    <span className="text-gray-500 text-xs">Services Affected:</span>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {(analysis.impact.services_affected as string[]).map((service, i) => (
                        <span key={i} className="text-xs px-2 py-1 bg-white/5 rounded text-gray-300">
                          {service}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Recommendation */}
              <div className="p-4 bg-cyber-green/10 border border-cyber-green/30 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Zap className="w-5 h-5 text-cyber-green" />
                  <h5 className="font-semibold text-cyber-green">Recommendation</h5>
                </div>
                <p className="text-sm text-gray-300">{analysis.recommendation}</p>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-gray-500">
              <Search className="w-12 h-12 mb-4 opacity-50" />
              <p>Select an incident to view analysis</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default RCA;