"use client";

import React, { useEffect, useState } from "react";
import { Loader2, AlertCircle } from "lucide-react";

interface ContributionDay {
  date: string;
  contributionCount: number;
  contributionLevel: "NONE" | "FIRST_QUARTILE" | "SECOND_QUARTILE" | "THIRD_QUARTILE" | "FOURTH_QUARTILE";
}

interface HeatmapData {
  totalContributions: number;
  contributions: ContributionDay[][];
}

export default function GithubHeatmap({ username }: { username: string }) {
  const [data, setData] = useState<HeatmapData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!username) return;

    const fetchData = async () => {
      setLoading(true);
      setError("");
      try {
        const res = await fetch(`https://github-contributions-api.deno.dev/${username}.json`);
        if (!res.ok) {
          throw new Error("User not found or API unavailable");
        }
        const json = await res.json();
        setData(json);
      } catch (err: any) {
        setError(err.message || "Failed to fetch GitHub data");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [username]);

  // Simplify month labels to approx 12 columns spacing across 52 weeks
  const MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  if (!username) {
    return (
      <div className="flex flex-col items-center justify-center py-10 text-gray-400 gap-3 border-2 border-dashed border-white/5 rounded-[1.5rem] bg-black/10">
        <span className="text-xs uppercase tracking-widest font-bold">Waiting for Connection</span>
        <span className="text-[10px] text-gray-500 font-medium max-w-[200px] text-center">Please enter your GitHub Username in profile editor to load your contributions.</span>
      </div>
    );
  }

  if (loading) {
     return (
       <div className="flex flex-col items-center justify-center py-16 text-emerald-500 gap-4 border-2 border-dashed border-emerald-500/10 rounded-[1.5rem] bg-emerald-500/5">
         <Loader2 className="w-8 h-8 animate-spin" />
         <span className="text-[11px] uppercase tracking-widest font-extrabold text-emerald-400/80">Fetching GitHub Graph...</span>
       </div>
     );
  }

  if (error) {
     return (
       <div className="flex flex-col items-center justify-center py-12 text-red-400 gap-3 border-2 border-dashed border-red-500/20 rounded-[1.5rem] bg-red-500/5">
         <AlertCircle className="w-8 h-8" />
         <span className="text-[11px] uppercase font-bold tracking-widest">{error}</span>
       </div>
     );
  }

  if (!data) return null;

  const getColorClass = (level: string) => {
    switch (level) {
      case "NONE": return "bg-white/5 hover:bg-white/10";
      case "FIRST_QUARTILE": return "bg-emerald-900/50 hover:bg-emerald-800/60";
      case "SECOND_QUARTILE": return "bg-emerald-700/70 hover:bg-emerald-600/80";
      case "THIRD_QUARTILE": return "bg-emerald-500/90 hover:bg-emerald-500";
      case "FOURTH_QUARTILE": return "bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.5)]";
      default: return "bg-white/5";
    }
  };

  return (
    <>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
         <h2 className="text-2xl font-extrabold tracking-tight text-white flex items-center gap-3">
            <span className="w-3 h-7 bg-gradient-to-b from-green-400 to-emerald-600 rounded-full inline-block"></span>
            My Activity
         </h2>
         <span className="text-[11px] font-extrabold tracking-widest uppercase text-emerald-400 bg-emerald-400/10 px-4 py-2 rounded-full border border-emerald-400/20 shadow-inner">
           {data.totalContributions} Contributions
         </span>
      </div>
      
      <div className="w-full overflow-x-auto pb-4 [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none]">
        <div className="min-w-[800px]">
           {/* Approximate Month Headers */}
           <div className="flex text-[10px] text-gray-500 font-bold uppercase tracking-widest w-full mb-3 ml-[30px] pr-4" style={{ gap: 'calc(100% / 13.5)' }}>
              {MONTH_LABELS.map(m => <span key={m}>{m}</span>)}
           </div>
           
           <div className="flex gap-4">
               {/* Days Column Label */}
               <div className="flex flex-col text-[10px] text-gray-500 font-bold uppercase tracking-widest justify-between py-1 h-[130px]">
                 <span className="invisible">M</span>
                 <span>M</span>
                 <span className="invisible">W</span>
                 <span>W</span>
                 <span className="invisible">F</span>
                 <span>F</span>
                 <span className="invisible">S</span>
               </div>
               
               {/* GitHub Grid Engine */}
               <div className="flex gap-[5px]">
                 {data.contributions.map((week, weekIdx) => (
                    <div key={weekIdx} className="flex flex-col gap-[5px]">
                      {week.map((day, dayIdx) => (
                         <div 
                           key={dayIdx} 
                           className={`w-[14px] h-[14px] rounded-[4px] transition-all duration-300 hover:scale-110 hover:ring-1 hover:ring-white/50 cursor-crosshair relative group ${getColorClass(day.contributionLevel)}`}
                         >
                            {/* Rich Tooltip Interaction */}
                            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-max px-3 py-1.5 bg-gray-950 border border-white/10 text-white text-[10px] font-bold rounded-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all shadow-2xl z-50 flex flex-col items-center">
                               <span className="text-emerald-400 mb-0.5">{day.contributionCount} contributions</span>
                               <span className="text-gray-400 font-medium">{new Date(day.date).toLocaleDateString(undefined, { month: 'long', day: 'numeric', year: 'numeric' })}</span>
                               <div className="absolute top-full left-1/2 -translate-x-1/2 border-4 border-transparent border-t-gray-950"></div>
                            </div>
                         </div>
                      ))}
                    </div>
                 ))}
               </div>
           </div>
        </div>
      </div>

      <div className="flex flex-col sm:flex-row sm:justify-between items-center mt-6 pt-6 border-t border-white/10 text-[10px] uppercase font-bold tracking-widest text-gray-500 gap-4">
         <a href={`https://github.com/${username}`} target="_blank" rel="noreferrer" className="hover:text-emerald-400 transition-colors flex items-center gap-1.5">
           Source: github.com/{username}
         </a>
         <div className="flex items-center gap-3">
            <span>Less</span>
            <div className="flex gap-1.5">
               <div className="w-[14px] h-[14px] rounded-[4px] bg-white/5"></div>
               <div className="w-[14px] h-[14px] rounded-[4px] bg-emerald-900/50"></div>
               <div className="w-[14px] h-[14px] rounded-[4px] bg-emerald-700/70"></div>
               <div className="w-[14px] h-[14px] rounded-[4px] bg-emerald-500/90"></div>
               <div className="w-[14px] h-[14px] rounded-[4px] bg-emerald-400"></div>
            </div>
            <span>More</span>
         </div>
      </div>
    </>
  );
}
