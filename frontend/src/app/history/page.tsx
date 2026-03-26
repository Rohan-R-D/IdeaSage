"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Search, Calendar, Target, ArrowRight, History as HistoryIcon, Clock, Loader2 } from "lucide-react";
import api from "@/lib/api";
import { cn } from "@/lib/utils";

export default function HistoryPage() {
  const router = useRouter();
  const [sessions, setSessions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const res = await api.get("/projects/history");
      setSessions(res.data);
    } catch (err) {
      console.error("History fetch failed:", err);
    } finally {
      setLoading(false);
    }
  };

  const filteredSessions = sessions.filter(s => 
    s.domain.toLowerCase().includes(search.toLowerCase()) ||
    s.difficulty.toLowerCase().includes(search.toLowerCase()) ||
    s.cards.some((c: any) => c.title.toLowerCase().includes(search.toLowerCase()))
  );

  if (loading) return <div className="flex-1 flex items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-violet-500" /></div>;

  return (
    <div className="container mx-auto px-4 py-12 max-w-5xl">
       <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-12">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3">
            <HistoryIcon className="w-8 h-8 text-violet-500" />
            Generation History
          </h1>
          <p className="text-gray-400 mt-2">Relive your past brainstorm sessions and explored ideas.</p>
        </div>

        <div className="relative group max-w-sm w-full">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500 group-focus-within:text-violet-400" />
          <input 
            type="text"
            placeholder="Search domains, skills, or titles..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-black/30 border border-white/10 rounded-2xl pl-11 pr-4 py-3 outline-none focus:border-violet-500 transition-all font-medium"
          />
        </div>
      </div>

      {filteredSessions.length === 0 ? (
        <div className="glass p-12 rounded-3xl text-center">
          <div className="w-16 h-16 bg-white/5 rounded-full flex items-center justify-center mx-auto mb-6 text-gray-600">
            <HistoryIcon className="w-8 h-8" />
          </div>
          <h2 className="text-2xl font-bold mb-2">No history found</h2>
          <p className="text-gray-400 mb-8">You haven't generated any project ideas yet. Ready to start?</p>
          <button 
            onClick={() => router.push("/generate")}
            className="bg-violet-600 text-white px-8 py-3 rounded-xl font-bold hover:bg-violet-700 transition-all"
          >
            Create Your First Project
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {filteredSessions.map((session, idx) => (
            <motion.div
              key={session.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
              onClick={() => router.push(`/results/${session.id}`)}
              className="group cursor-pointer glass p-6 rounded-2xl hover:border-violet-500/50 transition-all flex flex-col md:flex-row items-start md:items-center justify-between gap-6"
            >
              <div className="flex-1 space-y-3">
                <div className="flex items-center gap-3">
                  <span className="text-xs font-bold text-violet-400 bg-violet-400/10 px-2 py-0.5 rounded-full uppercase tracking-tight">
                    {session.domain}
                  </span>
                  <span className="text-[10px] text-gray-500 flex items-center gap-1 font-mono">
                    <Clock className="w-3 h-3" />
                    {new Date(session.created_at).toLocaleDateString()}
                  </span>
                </div>
                <h3 className="text-xl font-bold group-hover:text-white transition-colors">
                  {session.cards.length} Innovation Paths Found
                </h3>
                <div className="flex flex-wrap gap-4 text-sm text-gray-500">
                   <div className="flex items-center gap-1.5">
                     <Target className="w-4 h-4 text-cyan-400" />
                     {session.difficulty}
                   </div>
                   <div className="flex items-center gap-1.5">
                     <Calendar className="w-4 h-4 text-fuchsia-400" />
                     {session.duration}
                   </div>
                </div>
              </div>

              <div className="flex items-center gap-4">
                 <div className="flex -space-x-3">
                    {session.cards.slice(0, 3).map((c: any) => (
                      <div key={c.id} className="w-10 h-10 rounded-full bg-violet-600 border-2 border-[#0A0F1E] flex items-center justify-center text-[10px] font-bold">
                        {c.title[0]}
                      </div>
                    ))}
                    {session.cards.length > 3 && (
                      <div className="w-10 h-10 rounded-full bg-gray-800 border-2 border-[#0A0F1E] flex items-center justify-center text-[10px] font-bold text-gray-400">
                        +{session.cards.length - 3}
                      </div>
                    )}
                 </div>
                 <div className="p-3 rounded-full bg-white/5 group-hover:bg-violet-600 group-hover:text-white transition-all">
                    <ArrowRight className="w-5 h-5" />
                 </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
