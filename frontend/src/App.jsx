import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import { Play, RotateCcw, Activity, Cpu, Box, Layout, CheckCircle } from 'lucide-react';

const API_BASE = 'http://localhost:8001';

function App() {
  const [robots, setRobots] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [assignments, setAssignments] = useState([]);
  const [unassigned, setUnassigned] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [animating, setAnimating] = useState(false);
  const [currentAlgo, setCurrentAlgo] = useState(null);

  // Initialize environment
  const initialize = () => {
    const numRobots = Math.floor(Math.random() * 4) + 3; // 3-6
    const numTasks = Math.floor(Math.random() * 6) + 10; // Increased tasks for better DP demo
    
    const newRobots = Array.from({ length: numRobots }).map((_, i) => ({
      id: `robot-${i}`,
      pos: { x: Math.random() * 80 + 10, y: Math.random() * 80 + 10 },
      battery: 100,
      capacity: 100
    }));

    const newTasks = Array.from({ length: numTasks }).map((_, i) => ({
      id: `task-${i}`,
      pos: { x: Math.random() * 80 + 10, y: Math.random() * 80 + 10 },
      priority: Math.floor(Math.random() * 50) + 10,
      cost: Math.floor(Math.random() * 30) + 10
    }));

    setRobots(newRobots);
    setTasks(newTasks);
    setAssignments([]);
    setUnassigned([]);
    setStats(null);
    setCurrentAlgo(null);
    setAnimating(false);
  };

  useEffect(() => {
    initialize();
  }, []);

  const runAlgorithm = async (endpoint, label) => {
    if (animating) return;
    
    setLoading(true);
    setCurrentAlgo(label);
    try {
      const response = await axios.post(`${API_BASE}${endpoint}`, {
        robots,
        tasks
      });
      
      const newAssignments = response.data.assignments;
      setAssignments(newAssignments);
      setUnassigned(response.data.unassignedTasks);
      setStats(response.data.stats);
      setAnimating(true);

      // Duration calculation
      const maxTourLength = Math.max(...robots.map(r => {
        const t = newAssignments.filter(a => a.robotId === r.id);
        return t.length;
      }), 1);
      
      const totalTime = maxTourLength * 1500; // ms

      // Wait for animation to finish then sync state
      setTimeout(() => {
        reconcileState(newAssignments);
        setAnimating(false);
      }, totalTime + 500);

    } catch (error) {
      console.error("Algorithm failed:", error);
      alert("Failed to run algorithm.");
    }
    setLoading(false);
  };

  const reconcileState = (completedAssignments) => {
    if (completedAssignments.length === 0) return;

    // Update Robt positions to the end of their paths
    const newRobots = robots.map(robot => {
      const robotAsgs = completedAssignments.filter(a => a.robotId === robot.id);
      if (robotAsgs.length > 0) {
        const lastAsg = robotAsgs[robotAsgs.length - 1];
        return { ...robot, pos: lastAsg.path[1] };
      }
      return robot;
    });

    // Remove completed tasks
    const completedTaskIds = new Set(completedAssignments.map(a => a.taskId));
    const remainingTasks = tasks.filter(t => !completedTaskIds.has(t.id));

    setRobots(newRobots);
    setTasks(remainingTasks);
    setAssignments([]); // Clear lines after move
  };

  // Group assignments by robot to create tours
  const getRobotTour = (robotId) => {
    const robotAssignments = assignments.filter(a => a.robotId === robotId);
    if (robotAssignments.length === 0) return null;
    
    const waypoints = [robotAssignments[0].path[0]];
    robotAssignments.forEach(asgn => {
      waypoints.push(asgn.path[1]);
    });
    return waypoints;
  };

  return (
    <div className="flex-1 flex flex-col min-h-screen">
      <header className="header glass m-5">
        <div className="flex items-center gap-3">
          <Cpu className="text-indigo-400" size={32} />
          <div>
            <h1>Swarm Task Allocator</h1>
            <p className="text-xs text-slate-400">DAA-based Multi-Robot Coordination</p>
          </div>
        </div>
        
        <div className="flex gap-4">
          <button className="btn btn-outline" onClick={initialize}>
            <RotateCcw size={18} /> Reset All
          </button>
        </div>
      </header>

      <main className="flex-1 flex relative">
        <div className="canvas-container flex-1">
          <div className="grid-overlay"></div>
          
          {/* Paths / Tours */}
          <svg className="absolute inset-0 w-full h-full pointer-events-none" viewBox="0 0 100 100" preserveAspectRatio="none">
             {robots.map(robot => {
                const tour = getRobotTour(robot.id);
                if (!tour || tour.length < 2) return null;
                
                return (
                  <motion.polyline
                    key={`tour-${robot.id}-${currentAlgo}`}
                    points={tour.map(p => `${p.x},${p.y}`).join(' ')}
                    fill="none"
                    stroke={currentAlgo === 'D&C' ? '#f472b6' : '#6366f1'}
                    strokeWidth="0.2"
                    strokeDasharray="0.5,0.5"
                    initial={{ pathLength: 0, opacity: 0 }}
                    animate={{ pathLength: 1, opacity: 0.6 }}
                  />
                );
              })}
          </svg>

          {/* Status Overlay */}
          {animating && (
            <div className="absolute top-4 left-1/2 -translate-x-1/2 glass px-4 py-2 flex items-center gap-3 z-50">
              <div className="w-4 h-4 rounded-full bg-indigo-500 animate-ping"></div>
              <span className="text-xs font-bold uppercase tracking-widest text-indigo-300">Swarm in Motion...</span>
            </div>
          )}

          {/* Tasks */}
          {tasks.map(task => (
            <motion.div
              key={task.id}
              className="task"
              layoutId={task.id}
              style={{
                left: `${task.pos.x}%`,
                top: `${task.pos.y}%`,
                backgroundColor: unassigned.includes(task.id) ? '#475569' : '#10b981',
                opacity: unassigned.includes(task.id) ? 0.3 : 1,
              }}
            >
              <Box size={10} color="white" />
            </motion.div>
          ))}

          {/* Robots */}
          {robots.map(robot => {
            const tour = getRobotTour(robot.id);
            const xPoints = tour ? tour.map(p => `${p.x}%`) : [`${robot.pos.x}%`];
            const yPoints = tour ? tour.map(p => `${p.y}%`) : [`${robot.pos.y}%`];
            
            return (
              <motion.div
                key={robot.id}
                className="robot"
                animate={{
                  left: xPoints,
                  top: yPoints,
                }}
                transition={{ 
                  duration: tour ? tour.length * 1.5 : 0.5, 
                  ease: "linear"
                }}
                style={{
                  backgroundColor: currentAlgo === 'D&C' ? '#ec4899' : '#6366f1'
                }}
              >
              </motion.div>
            );
          })}
        </div>

        {/* Side Panels */}
        <div className="flex flex-col gap-5 p-5 w-80">
          <div className="glass p-5">
            <h3 className="text-sm font-bold mb-4 flex items-center gap-2">
              <Activity size={16} /> ALGORITHMS
            </h3>
            <div className="grid gap-3">
              <button className={`btn ${currentAlgo === 'Greedy' ? 'btn-primary' : 'btn-outline'}`} onClick={() => runAlgorithm('/greedy-assign', 'Greedy')} disabled={loading || animating}>Greedy</button>
              <button className={`btn ${currentAlgo === 'DP' ? 'btn-primary' : 'btn-outline'}`} onClick={() => runAlgorithm('/dp-optimize', 'DP')} disabled={loading || animating}>Knapsack (DP)</button>
              <button className={`btn ${currentAlgo === 'B&B' ? 'btn-primary' : 'btn-outline'}`} onClick={() => runAlgorithm('/bnb-optimize', 'B&B')} disabled={loading || animating}>B&B (TSP)</button>
              <button className={`btn ${currentAlgo === 'D&C' ? 'btn-primary' : 'btn-outline'}`} onClick={() => runAlgorithm('/divide-region', 'D&C')} disabled={loading || animating}>Divide & Conquer</button>
            </div>
          </div>

          <AnimatePresence>
            {stats && (
              <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="glass p-5">
                <h3 className="text-sm font-bold mb-4 flex items-center gap-2"><Layout size={16} /> ANALYSIS: {currentAlgo}</h3>
                <div className="space-y-4">
                  <div className="stat-item"><span className="stat-label">Execution Time</span><span className="stat-value text-indigo-400">{stats.executionTimeMs.toFixed(2)} ms</span></div>
                  <div className="stat-item"><span className="stat-label">Tasks Allocated</span><span className="stat-value text-emerald-400">{stats.tasksCompleted} / {tasks.length + assignments.length}</span></div>
                  <div className="stat-item"><span className="stat-label">Total Cost (Dist)</span><span className="stat-value">{stats.totalCost.toFixed(0)} units</span></div>
                  <div className="mt-4 pt-4 border-t border-white/10">
                    <p className="text-[10px] text-slate-500 uppercase tracking-widest font-bold mb-1">Complexity</p>
                    <p className="text-xs text-slate-300">
                      {currentAlgo === 'Greedy' && 'O(N*M) - Selection Sorting approach'}
                      {currentAlgo === 'DP' && 'O(R * C) - Pseudo-polynomial'}
                      {currentAlgo === 'B&B' && 'O(2^N) - Pruned search tree'}
                      {currentAlgo === 'D&C' && 'O(N log N) - Spatial partitioning'}
                    </p>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>

      <footer className="p-4 text-center text-[10px] text-slate-500 uppercase tracking-widest">
        Design and Analysis of Algorithms Simulation • Swarm Robotics
      </footer>
    </div>
  );
}

export default App;
