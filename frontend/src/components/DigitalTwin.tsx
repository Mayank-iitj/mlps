import { useState, useEffect, useCallback, useMemo } from 'react';
import { motion } from 'framer-motion';
import ReactFlow, {
  Node as FlowNode,
  Edge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  MarkerType,
  NodeTypes,
  Handle,
  Position
} from 'reactflow';
import 'reactflow/dist/style.css';
import { Network, Server, Cpu, Wifi, MapPin, RefreshCw } from 'lucide-react';
import { getTopology, getLatestTelemetry } from '../lib/api';
import { Node, Link, Telemetry } from '../lib/types';

interface CustomNodeData {
  label: string;
  node: Node;
  telemetry?: Record<string, any>;
}

const statusColors = {
  healthy: '#00ff88',
  warning: '#ffaa00',
  critical: '#ff3366',
  offline: '#6b7280'
};

// Custom node component
function CustomNode({ data }: { data: CustomNodeData }) {
  const color = statusColors[data.node.status as keyof typeof statusColors] || statusColors.healthy;

  return (
    <div className="glass-card px-4 py-3 rounded-lg min-w-[180px]">
      <Handle type="target" position={Position.Top} className="!bg-cyber-cyan" />
      <div className="flex items-center gap-3">
        <div
          className="w-10 h-10 rounded-lg flex items-center justify-center"
          style={{ backgroundColor: `${color}20`, border: `2px solid ${color}` }}
        >
          {data.node.type === 'router' && <Cpu className="w-5 h-5" style={{ color }} />}
          {data.node.type === 'datacenter' && <Server className="w-5 h-5" style={{ color }} />}
          {data.node.type === 'site' && <MapPin className="w-5 h-5" style={{ color }} />}
          {data.node.type === 'switch' && <Wifi className="w-5 h-5" style={{ color }} />}
        </div>
        <div>
          <p className="text-sm font-semibold text-white">{data.label}</p>
          <p className="text-xs text-gray-400">{data.node.location}</p>
          <p className="text-xs" style={{ color }}>{data.node.status.toUpperCase()}</p>
        </div>
      </div>
      {data.telemetry && (
        <div className="mt-2 pt-2 border-t border-white/10 grid grid-cols-2 gap-2 text-xs">
          <div>
            <span className="text-gray-500">CPU:</span>
            <span className="ml-1 text-cyber-cyan">{data.telemetry.cpu?.value?.toFixed(0) || 0}%</span>
          </div>
          <div>
            <span className="text-gray-500">MEM:</span>
            <span className="ml-1 text-cyber-cyan">{data.telemetry.memory?.value?.toFixed(0) || 0}%</span>
          </div>
        </div>
      )}
      <Handle type="source" position={Position.Bottom} className="!bg-cyber-cyan" />
    </div>
  );
}

const nodeTypes: NodeTypes = {
  custom: CustomNode
};

function DigitalTwin() {
  const [nodes, setNodes, onNodesChange] = useNodesState<FlowNode>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [topology, setTopology] = useState<{ nodes: Node[]; links: Link[] }>({ nodes: [], links: [] });
  const [loading, setLoading] = useState(true);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [nodeTelemetry, setNodeTelemetry] = useState<Record<string, any>>({});

  useEffect(() => {
    loadTopology();
  }, []);

  const loadTopology = async () => {
    try {
      const data = await getTopology();
      setTopology(data);

      // Load telemetry for all nodes
      const telemetryMap: Record<string, any> = {};
      for (const node of data.nodes) {
        try {
          const telData = await getLatestTelemetry(node.id);
          const metrics: Record<string, any> = {};
          telData.forEach((t: Telemetry) => {
            metrics[t.metric] = t;
          });
          telemetryMap[node.id] = metrics;
        } catch {
          // Ignore errors for individual nodes
        }
      }
      setNodeTelemetry(telemetryMap);

      // Convert to React Flow format
      const flowNodes: FlowNode[] = data.nodes.map((node, index) => ({
        id: String(node.id),
        type: 'custom',
        position: {
          x: 250 + (index % 5) * 200 + Math.random() * 50,
          y: 150 + Math.floor(index / 5) * 150 + Math.random() * 50
        },
        data: {
          label: node.name,
          node,
          telemetry: telemetryMap[node.id]
        }
      }));

      const flowEdges: Edge[] = data.links.map((link) => ({
        id: String(link.id),
        source: String(link.source_id),
        target: String(link.target_id),
        type: 'smoothstep',
        animated: link.status === 'active',
        style: {
          stroke: link.status === 'active' ? '#00f0ff' :
                  link.status === 'degraded' ? '#ffaa00' : '#ff3366',
          strokeWidth: 2,
          opacity: 0.7
        },
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: link.status === 'active' ? '#00f0ff' :
                 link.status === 'degraded' ? '#ffaa00' : '#ff3366'
        }
      }));

      setNodes(flowNodes);
      setEdges(flowEdges);
    } catch (error) {
      console.error('Error loading topology:', error);
    } finally {
      setLoading(false);
    }
  };

  const onNodeClick = useCallback((_: React.MouseEvent, node: FlowNode) => {
    setSelectedNode(node.data.node);
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin w-12 h-12 border-4 border-cyber-cyan border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="h-full flex">
      {/* Main Digital Twin View */}
      <div className="flex-1">
        <div className="p-4 border-b border-cyber-cyan/10 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Network className="w-6 h-6 text-cyber-cyan" />
            <h1 className="text-xl font-bold text-white font-mono">Digital Twin Engine</h1>
            <span className="text-sm text-gray-400">
              {topology.nodes.length} nodes, {topology.links.length} links
            </span>
          </div>
          <button
            onClick={loadTopology}
            className="flex items-center gap-2 px-4 py-2 bg-cyber-cyan/10 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/20 transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
            Refresh
          </button>
        </div>

        <div className="h-[calc(100vh-80px)]">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onNodeClick={onNodeClick}
            nodeTypes={nodeTypes}
            fitView
            fitViewOptions={{ padding: 0.2 }}
            className="bg-cyber-black"
          >
            <Background color="#1f2937" gap={50} size={1} />
            <Controls className="!bg-cyber-darker !border-cyber-cyan/20" />
            <MiniMap
              nodeColor={(node) => statusColors[node.data?.node?.status as keyof typeof statusColors] || statusColors.healthy}
              maskColor="rgba(10, 14, 23, 0.8)"
              className="!bg-cyber-darker !border-cyber-cyan/20"
            />
          </ReactFlow>
        </div>
      </div>

      {/* Node Details Panel */}
      {selectedNode && (
        <motion.div
          initial={{ x: 300, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: 300, opacity: 0 }}
          className="w-80 glass border-l border-cyber-cyan/10 p-4 overflow-y-auto"
        >
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white font-mono">Node Details</h2>
            <button
              onClick={() => setSelectedNode(null)}
              className="text-gray-400 hover:text-white"
            >
              ✕
            </button>
          </div>

          <div className="space-y-4">
            <div className="p-4 bg-white/5 rounded-lg">
              <h3 className="text-xl font-bold text-cyber-cyan mb-2">{selectedNode.name}</h3>
              <div className="grid grid-cols-2 gap-2 text-sm">
                <div>
                  <span className="text-gray-500">Type:</span>
                  <span className="ml-2 text-white">{selectedNode.type}</span>
                </div>
                <div>
                  <span className="text-gray-500">Status:</span>
                  <span
                    className="ml-2 font-semibold"
                    style={{ color: statusColors[selectedNode.status as keyof typeof statusColors] }}
                  >
                    {selectedNode.status.toUpperCase()}
                  </span>
                </div>
                <div>
                  <span className="text-gray-500">Location:</span>
                  <span className="ml-2 text-white">{selectedNode.location || 'N/A'}</span>
                </div>
                <div>
                  <span className="text-gray-500">Region:</span>
                  <span className="ml-2 text-white">{selectedNode.region || 'N/A'}</span>
                </div>
              </div>
              {selectedNode.ip_address && (
                <div className="mt-2 pt-2 border-t border-white/10">
                  <span className="text-gray-500">IP:</span>
                  <span className="ml-2 text-white font-mono">{selectedNode.ip_address}</span>
                </div>
              )}
            </div>

            {/* Telemetry */}
            {nodeTelemetry[selectedNode.id] && (
              <div className="p-4 bg-white/5 rounded-lg">
                <h4 className="text-sm font-semibold text-white mb-3">Live Telemetry</h4>
                <div className="space-y-2">
                  {Object.entries(nodeTelemetry[selectedNode.id]).map(([metric, data]: [string, any]) => (
                    <div key={metric} className="flex items-center justify-between">
                      <span className="text-xs text-gray-400 capitalize">{metric}</span>
                      <span className="text-sm text-cyber-cyan font-mono">
                        {data?.value?.toFixed(1)} {data?.unit || ''}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Related Links */}
            <div className="p-4 bg-white/5 rounded-lg">
              <h4 className="text-sm font-semibold text-white mb-3">Connected Links</h4>
              <div className="space-y-2">
                {topology.links
                  .filter(l => l.source_id === selectedNode.id || l.target_id === selectedNode.id)
                  .map(link => (
                    <div key={link.id} className="text-xs">
                      <span className="text-gray-400">
                        {link.source_id === selectedNode.id ? link.target?.name : link.source?.name}
                      </span>
                      <span className={`ml-2 px-1 rounded ${
                        link.status === 'active' ? 'bg-cyber-green/20 text-cyber-green' :
                        link.status === 'degraded' ? 'bg-cyber-amber/20 text-cyber-amber' :
                        'bg-cyber-red/20 text-cyber-red'
                      }`}>
                        {link.status}
                      </span>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}

export default DigitalTwin;