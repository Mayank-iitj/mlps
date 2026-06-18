import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  Network,
  Shield,
  AlertTriangle,
  Bot,
  Activity,
  FileText,
  Settings,
  ChevronRight,
  Zap,
  Cpu,
  Wifi,
  Server,
  Map,
  Clock,
  TrendingUp
} from 'lucide-react';

import Dashboard from './components/Dashboard';
import DigitalTwin from './components/DigitalTwin';
import Copilot from './components/Copilot';
import Predictions from './components/Predictions';
import Security from './components/Security';
import RCA from './components/RCA';
import Recovery from './components/Recovery';
import Simulation from './components/Simulation';
import Reports from './components/Reports';

type View = 'dashboard' | 'digital-twin' | 'copilot' | 'predictions' | 'security' | 'rca' | 'recovery' | 'simulation' | 'reports';

interface NavItem {
  id: View;
  label: string;
  icon: React.ElementType;
}

const navItems: NavItem[] = [
  { id: 'dashboard', label: 'Executive Dashboard', icon: LayoutDashboard },
  { id: 'digital-twin', label: 'Digital Twin', icon: Network },
  { id: 'predictions', label: 'Predictions', icon: TrendingUp },
  { id: 'copilot', label: 'AI Copilot', icon: Bot },
  { id: 'security', label: 'Security', icon: Shield },
  { id: 'rca', label: 'Root Cause Analysis', icon: AlertTriangle },
  { id: 'recovery', label: 'Recovery Advisor', icon: Zap },
  { id: 'simulation', label: 'Network Time Machine', icon: Clock },
  { id: 'reports', label: 'Reports', icon: FileText },
];

function App() {
  const [activeView, setActiveView] = useState<View>('dashboard');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const renderView = useCallback(() => {
    switch (activeView) {
      case 'dashboard':
        return <Dashboard />;
      case 'digital-twin':
        return <DigitalTwin />;
      case 'copilot':
        return <Copilot />;
      case 'predictions':
        return <Predictions />;
      case 'security':
        return <Security />;
      case 'rca':
        return <RCA />;
      case 'recovery':
        return <Recovery />;
      case 'simulation':
        return <Simulation />;
      case 'reports':
        return <Reports />;
      default:
        return <Dashboard />;
    }
  }, [activeView]);

  return (
    <div className="flex h-screen bg-cyber-black overflow-hidden">
      {/* Sidebar */}
      <motion.aside
        initial={false}
        animate={{ width: sidebarCollapsed ? 80 : 260 }}
        className="h-full glass border-r border-cyber-cyan/10 flex flex-col"
      >
        {/* Logo */}
        <div className="h-16 flex items-center justify-between px-4 border-b border-cyber-cyan/10">
          <AnimatePresence mode="wait">
            {!sidebarCollapsed && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex items-center gap-3"
              >
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-cyber-cyan to-cyber-magenta flex items-center justify-center">
                  <Network className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h1 className="text-lg font-bold text-white font-mono">MPLS</h1>
                  <p className="text-xs text-cyber-cyan">Guardian AI</p>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
          {sidebarCollapsed && (
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-cyber-cyan to-cyber-magenta flex items-center justify-center mx-auto">
              <Network className="w-6 h-6 text-white" />
            </div>
          )}
        </div>

        {/* Navigation */}
        <nav className="flex-1 py-4 overflow-y-auto">
          <ul className="space-y-1 px-3">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;

              return (
                <li key={item.id}>
                  <button
                    onClick={() => setActiveView(item.id)}
                    className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg transition-all duration-300 ${
                      isActive
                        ? 'bg-cyber-cyan/10 text-cyber-cyan border border-cyber-cyan/30 glow-cyan'
                        : 'text-gray-400 hover:text-white hover:bg-white/5'
                    }`}
                  >
                    <Icon className={`w-5 h-5 ${isActive ? 'text-cyber-cyan' : ''}`} />
                    <AnimatePresence mode="wait">
                      {!sidebarCollapsed && (
                        <motion.span
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          exit={{ opacity: 0 }}
                          className="text-sm font-medium"
                        >
                          {item.label}
                        </motion.span>
                      )}
                    </AnimatePresence>
                    {isActive && !sidebarCollapsed && (
                      <ChevronRight className="w-4 h-4 ml-auto text-cyber-cyan" />
                    )}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>

        {/* Collapse button */}
        <div className="p-3 border-t border-cyber-cyan/10">
          <button
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            className="w-full flex items-center justify-center py-2 rounded-lg text-gray-500 hover:text-white hover:bg-white/5 transition-colors"
          >
            <ChevronRight className={`w-5 h-5 transition-transform ${sidebarCollapsed ? 'rotate-180' : ''}`} />
          </button>
        </div>
      </motion.aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto bg-grid">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeView}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
            className="h-full"
          >
            {renderView()}
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  );
}

export default App;