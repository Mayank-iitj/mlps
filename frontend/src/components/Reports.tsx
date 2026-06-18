import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { FileText, Download, Calendar, BarChart3, Shield, Activity, ClipboardList, Loader2 } from 'lucide-react';
import { generateReport } from '../lib/api';
import { ReportResponse } from '../lib/types';

const reportTypes = [
  { id: 'executive', label: 'Executive Summary', icon: BarChart3, description: 'High-level network overview for leadership' },
  { id: 'incidents', label: 'Incident Report', icon: Activity, description: 'Detailed incident analysis and trends' },
  { id: 'compliance', label: 'Compliance Report', icon: Shield, description: 'Security and compliance status' },
  { id: 'daily_ops', label: 'Daily Operations', icon: ClipboardList, description: 'Day-to-day operational summary' }
];

function Reports() {
  const [selectedReport, setSelectedReport] = useState<string>('executive');
  const [reportData, setReportData] = useState<ReportResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [generated, setGenerated] = useState(false);

  const generateReportHandler = async () => {
    setLoading(true);
    setGenerated(false);
    try {
      const data = await generateReport(selectedReport);
      setReportData(data);
      setGenerated(true);
    } catch (error) {
      console.error('Error generating report:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <FileText className="w-8 h-8 text-cyber-cyan" />
        <div>
          <h1 className="text-2xl font-bold text-white font-mono">Report Generator</h1>
          <p className="text-gray-400">Generate operational and executive reports</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Report Type Selection */}
        <div className="glass-card p-6 rounded-xl">
          <h3 className="text-lg font-semibold text-white mb-4 font-mono">Report Types</h3>
          <div className="space-y-3">
            {reportTypes.map((report, index) => {
              const Icon = report.icon;
              return (
                <motion.button
                  key={report.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  onClick={() => setSelectedReport(report.id)}
                  className={`w-full p-4 rounded-lg flex items-start gap-3 transition-all ${
                    selectedReport === report.id
                      ? 'bg-cyber-cyan/20 text-white border border-cyber-cyan/50'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:border-white/20'
                  }`}
                >
                  <Icon className={`w-5 h-5 mt-1 ${
                    selectedReport === report.id ? 'text-cyber-cyan' : ''
                  }`} />
                  <div className="text-left">
                    <p className="text-sm font-semibold">{report.label}</p>
                    <p className="text-xs text-gray-500 mt-1">{report.description}</p>
                  </div>
                </motion.button>
              );
            })}
          </div>

          {/* Generate Button */}
          <button
            onClick={generateReportHandler}
            disabled={loading}
            className="w-full mt-6 py-4 bg-gradient-to-r from-cyber-cyan to-cyber-magenta text-white rounded-lg font-semibold transition-all hover:opacity-90 disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {loading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Download className="w-5 h-5" />
            )}
            Generate Report
          </button>
        </div>

        {/* Report Preview */}
        <div className="lg:col-span-2 glass-card p-6 rounded-xl">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white font-mono">Report Preview</h3>
            {generated && (
              <div className="flex items-center gap-2 text-xs text-cyber-green">
                <Calendar className="w-3 h-3" />
                Generated: {new Date().toLocaleString()}
              </div>
            )}
          </div>

          {reportData ? (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-4"
            >
              {/* Report Summary */}
              <div className="p-6 bg-white/5 rounded-lg border border-cyber-cyan/20">
                <div className="flex items-center gap-3 mb-4">
                  {reportTypes.find(r => r.id === reportData.report_type)?.icon && (
                    React.createElement(reportTypes.find(r => r.id === reportData.report_type)!.icon, {
                      className: "w-6 h-6 text-cyber-cyan"
                    })
                  )}
                  <h4 className="text-xl font-bold text-white capitalize">
                    {reportData.report_type.replace('_', ' ')} Report
                  </h4>
                </div>
                <p className="text-gray-300">{reportData.summary}</p>
              </div>

              {/* Report Data */}
              <div className="p-4 bg-white/5 rounded-lg">
                <pre className="text-xs text-gray-400 overflow-x-auto">
                  {JSON.stringify(reportData.data, null, 2)}
                </pre>
              </div>

              {/* Action Buttons */}
              <div className="flex gap-3">
                <button className="flex-1 py-3 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-colors flex items-center justify-center gap-2">
                  <Download className="w-4 h-4" />
                  Download JSON
                </button>
                <button className="flex-1 py-3 bg-white/5 text-gray-300 rounded-lg hover:bg-white/10 transition-colors flex items-center justify-center gap-2">
                  <FileText className="w-4 h-4" />
                  Download PDF
                </button>
              </div>
            </motion.div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-gray-500">
              <FileText className="w-12 h-12 mb-4 opacity-50" />
              <p>Select a report type and click Generate</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Reports;