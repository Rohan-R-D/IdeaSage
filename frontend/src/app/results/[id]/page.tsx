"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ProjectCard } from "@/components/projects/ProjectCard";
import api from "@/lib/api";
import { motion } from "framer-motion";
import { Sparkles, Calendar, Users, Target, Loader2 } from "lucide-react";

export default function ResultsGrid() {
  const { id } = useParams();
  const router = useRouter();
  const [project, setProject] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [bookmarkedIds, setBookmarkedIds] = useState<number[]>([]);

  useEffect(() => {
    const fetchResults = async () => {
      try {
        const res = await api.get(`/projects/${id}`);
        setProject(res.data);
      } catch (err) {
        setError("Failed to load results.");
      } finally {
        setLoading(false);
      }
    };

    if (id) fetchResults();
  }, [id]);

  const handleSave = async (cardId: number) => {
    try {
      await api.post("/bookmarks", { card_id: cardId });
      setBookmarkedIds(prev => [...prev, cardId]);
    } catch (err: any) {
      console.error("Failed to bookmark:", err);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-8">
        <Loader2 className="w-12 h-12 text-violet-500 animate-spin mb-4" />
        <p className="text-gray-400 font-medium tracking-wide">Compiling results...</p>
      </div>
    );
  }

  if (error || !project) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-8 text-center">
        <h2 className="text-2xl font-bold mb-2">Oops!</h2>
        <p className="text-gray-400 mb-6">{error}</p>
        <button 
          onClick={() => router.push("/generate")}
          className="bg-violet-600 text-white px-6 py-2 rounded-xl"
        >
          Back to Generator
        </button>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-12">
      {/* Session Summary Header */}
      <motion.div 
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-12 text-center"
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 mb-4 rounded-full bg-violet-500/10 text-violet-300 text-xs font-bold border border-violet-500/20">
          <Sparkles className="w-3 h-3" />
          GENERATED IDEAS
        </div>
        <h1 className="text-4xl font-bold mb-6 italic">{project.domain} Solutions</h1>
        
        <div className="flex flex-wrap items-center justify-center gap-6 text-sm text-gray-400">
          <div className="flex items-center gap-2">
            <Target className="w-4 h-4 text-cyan-400" />
            <span>{project.difficulty}</span>
          </div>
          <div className="flex items-center gap-2">
            <Calendar className="w-4 h-4 text-violet-400" />
            <span>{project.duration}</span>
          </div>
          <div className="flex items-center gap-2">
            <Users className="w-4 h-4 text-fuchsia-400" />
            <span>Team of {project.team_size}</span>
          </div>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {project.cards.map((card: any) => (
          <ProjectCard 
            key={card.id} 
            card={card} 
            onSave={handleSave} 
            isSaved={bookmarkedIds.includes(card.id)}
          />
        ))}
      </div>

      <div className="mt-16 text-center">
        <p className="text-gray-500 text-sm mb-4 italic">Not happy with these? Try adjusting your skills or project duration.</p>
        <button 
          onClick={() => router.push("/generate")}
          className="glass hover:bg-white/5 px-8 py-3 rounded-xl font-bold transition-all"
        >
          Re-generate Ideas
        </button>
      </div>
    </div>
  );
}
