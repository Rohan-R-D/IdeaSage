"use client";

import { motion } from "framer-motion";
import { useState } from "react";
import { ArrowRight, Bookmark, DollarSign, Activity, ListPlus, CheckSquare } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";
import api from "@/lib/api";

interface ProjectCardProps {
  card: {
    id: number;
    title: string;
    description: string;
    tech_stack: string[];
    scores: Record<string, number>;
    ai_confidence: number;
    cost_estimate: string;
  };
  onSave?: (id: number) => void;
  isSaved?: boolean;
}

export function ProjectCard({ card, onSave, isSaved }: ProjectCardProps) {
  const [addingToKanban, setAddingToKanban] = useState(false);
  const [added, setAdded] = useState(false);

  const handleAddToKanban = async () => {
    if (added || addingToKanban) return;
    setAddingToKanban(true);
    try {
      const userRes = await api.get("/users/me");
      await api.post("/kanban/add", {
        user_email: userRes.data.email,
        project_id: card.id,
      });
      setAdded(true);
      setTimeout(() => setAdded(false), 3000); // Reset visual after sum time
    } catch (err) {
      console.error("Failed to add to Kanban", err);
    } finally {
      setAddingToKanban(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -5 }}
      className="group flex flex-col glass rounded-2xl overflow-hidden hover:border-violet-500/50 transition-all duration-300"
    >
      <div className="p-6 flex-1">
        <div className="flex items-start justify-between mb-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2 mb-1">
              <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-widest text-violet-400 bg-violet-400/10 px-2 py-0.5 rounded-full">
                <Activity className="w-3 h-3" />
                {Math.round(card.ai_confidence * 100)}% Confidence
              </span>
            </div>
            <h3 className="text-xl font-bold group-hover:text-violet-400 transition-colors leading-tight">
              {card.title}
            </h3>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleAddToKanban}
              className={cn(
                "p-2 rounded-xl transition-all",
                added ? "bg-cyan-600 text-white" : "bg-white/5 text-gray-400 hover:text-white"
              )}
              title="Add to Kanban"
            >
              {added ? <CheckSquare className="w-5 h-5" /> : <ListPlus className="w-5 h-5" />}
            </button>
            <button
              onClick={() => onSave?.(card.id)}
              className={cn(
                "p-2 rounded-xl transition-all",
                isSaved ? "bg-violet-600 text-white" : "bg-white/5 text-gray-400 hover:text-white"
              )}
            >
              <Bookmark className={cn("w-5 h-5", isSaved && "fill-current")} />
            </button>
          </div>
        </div>

        <p className="text-gray-400 text-sm line-clamp-3 mb-6 leading-relaxed">
          {card.description}
        </p>

        <div className="flex flex-wrap gap-1.5 mb-6">
          {card.tech_stack.slice(0, 4).map((tech) => (
            <span key={tech} className="text-[11px] font-medium bg-black/40 text-gray-300 px-2.5 py-1 rounded-lg border border-white/5">
              {tech}
            </span>
          ))}
          {card.tech_stack.length > 4 && (
            <span className="text-[11px] font-medium bg-black/40 text-gray-500 px-2.5 py-1 rounded-lg border border-white/5">
              +{card.tech_stack.length - 4} more
            </span>
          )}
        </div>

        {/* Scores Grid */}
        <div className="grid grid-cols-2 gap-x-4 gap-y-3 pt-4 border-t border-white/5">
          {Object.entries(card.scores).map(([key, val]) => (
            <div key={key} className="space-y-1">
              <div className="flex justify-between text-[10px] items-center">
                <span className="text-gray-500 capitalize">{key.replace("_", " ")}</span>
                <span className="text-violet-300 font-bold">{val}/10</span>
              </div>
              <div className="h-1 w-full bg-white/5 rounded-full overflow-hidden">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${val * 10}%` }}
                  className="h-full bg-gradient-to-r from-violet-600 to-cyan-500"
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="px-6 py-4 bg-white/[0.02] border-t border-white/5 flex items-center justify-between">
        <div className="flex items-center gap-4 text-[11px] text-gray-500">
          <div className="flex items-center gap-1">
            <DollarSign className="w-3 h-3" />
            {card.cost_estimate.split(" ")[0]}
          </div>
        </div>
        <Link
          href={`/projects/${card.id}`}
          className="inline-flex items-center gap-1.5 text-sm font-bold text-white group-hover:text-cyan-400 transition-colors"
        >
          Details
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    </motion.div>
  );
}
