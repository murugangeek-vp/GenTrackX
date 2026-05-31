'use client';

import React, { useState, useEffect } from 'react';
import { api } from '@/lib/api';
import { LayoutDashboard, FileText, CheckSquare, ListTodo, ShieldAlert, Sliders, MessageSquare, Plus, LogOut } from 'lucide-react';

export default function Home() {
  const [token, setToken] = useState<string>('');
  const [username, setUsername] = useState<string>('');
  const [role, setRole] = useState<string>('');
  const [projects, setProjects] = useState<any[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>('');
  const [activeTab, setActiveTab] = useState<string>('dashboard');

  useEffect(() => {
    const storedToken = localStorage.getItem('token') || '';
    const storedUsername = localStorage.getItem('username') || '';
    const storedRole = localStorage.getItem('role') || '';
    
    setToken(storedToken);
    setUsername(storedUsername);
    setRole(storedRole);
    
    if (storedToken) {
      loadProjects();
    }
  }, [token]);

  const loadProjects = async () => {
    try {
      const data = await api.get('/projects');
      setProjects(data);
      if (data.length > 0 && !selectedProjectId) {
        setSelectedProjectId(data[0].id.toString());
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleLogout = () => {
    localStorage.clear();
    setToken('');
    window.location.reload();
  };

  if (!token) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-950 p-4">
        <div className="bg-slate-900 border border-slate-800 p-8 rounded-2xl w-full max-w-md text-center">
          <h1 className="text-2xl font-bold mb-4">Enterprise EAARW Platform</h1>
          <p className="text-sm text-slate-400 mb-6">Please log in to continue through local Python app runner.</p>
          <a href="http://localhost:8000" target="_blank" rel="noopener noreferrer" className="inline-block w-full py-3 bg-indigo-600 hover:bg-indigo-500 text-white font-medium rounded-xl transition-all">
            Access Local Application (Port 8000)
          </a>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex bg-slate-950 text-slate-200">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col p-4">
        <div className="flex items-center gap-3 px-3 py-4 mb-6">
          <div className="h-8 w-8 bg-indigo-600 rounded-lg flex items-center justify-center font-bold">E</div>
          <h2 className="font-bold text-lg">EAARW Workbook</h2>
        </div>

        <nav class="flex-1 space-y-1">
          <button onClick={() => setActiveTab('dashboard')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'dashboard' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <LayoutDashboard size={18} /> Dashboard
          </button>
          <button onClick={() => setActiveTab('requirements')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'requirements' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <FileText size={18} /> Requirements
          </button>
          <button onClick={() => setActiveTab('reviews')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'reviews' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <CheckSquare size={18} /> Reviews
          </button>
          <button onClick={() => setActiveTab('pm')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'pm' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <ListTodo size={18} /> Backlog
          </button>
          <button onClick={() => setActiveTab('support')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'support' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <ShieldAlert size={18} /> Incidents
          </button>
          <button onClick={() => setActiveTab('admin')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'admin' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <Sliders size={18} /> Config Admin
          </button>
          <button onClick={() => setActiveTab('copilot')} className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-sm transition-all ${activeTab === 'copilot' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'}`}>
            <MessageSquare size={18} /> Copilot Chat
          </button>
        </nav>

        <div className="mt-auto pt-4 border-t border-slate-800 flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold">{username}</p>
            <span className="text-[10px] text-slate-400">{role}</span>
          </div>
          <button onClick={handleLogout} className="text-slate-400 hover:text-red-400 p-1">
            <LogOut size={16} />
          </button>
        </div>
      </aside>

      {/* Main Content Pane */}
      <main class="flex-1 flex flex-col min-w-0">
        <header className="h-16 border-b border-slate-800 flex items-center justify-between px-8 bg-slate-900/50">
          <h1 className="text-lg font-bold capitalize">{activeTab} Panel</h1>
          <div className="flex items-center gap-4">
            <select value={selectedProjectId} onChange={(e) => setSelectedProjectId(e.target.value)} className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-1.5 text-sm text-slate-300">
              {projects.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
        </header>

        <div className="p-8 flex-1 overflow-y-auto">
          <p className="text-slate-400 text-sm italic">
            This is the Next.js React UI module. For dynamic execution, utilize the Python application serving the unified interface at <a href="http://localhost:8000" target="_blank" className="text-indigo-400 underline">http://localhost:8000</a>.
          </p>
        </div>
      </main>
    </div>
  );
}
