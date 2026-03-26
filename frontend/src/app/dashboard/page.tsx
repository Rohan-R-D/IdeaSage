"use client";

import { useEffect, useState } from "react";
import { 
  Chart as ChartJS, 
  ArcElement, 
  Tooltip, 
  Legend, 
  CategoryScale, 
  LinearScale, 
  PointElement, 
  LineElement, 
  Title, 
  BarElement 
} from "chart.js";
import { Doughnut, Line, Bar } from "react-chartjs-2";
import { LayoutDashboard, Sparkles, Bookmark, Zap, Activity, Info, Loader2 } from "lucide-react";
import api from "@/lib/api";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

// Register ChartJS
ChartJS.register(
  ArcElement, 
  Tooltip, 
  Legend, 
  CategoryScale, 
  LinearScale, 
  PointElement, 
  LineElement, 
  Title, 
  BarElement
);

export default function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await api.get("/analytics/summary");
        setData(res.data);
      } catch (err) {
        console.error("Failed to fetch analytics:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  if (loading) return <div className="flex-1 flex items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-violet-500" /></div>;

  if (!data) return <div className="p-8 text-center">Failed to load analytics.</div>;

  const domainChartData = {
    labels: (data.domains || []).map((d: any) => d.name),
    datasets: [{
      label: "Generations",
      data: (data.domains || []).map((d: any) => d.count),
      backgroundColor: [
        "rgba(124, 58, 237, 0.6)",
        "rgba(6, 182, 212, 0.6)",
        "rgba(217, 70, 239, 0.6)",
        "rgba(245, 158, 11, 0.6)",
        "rgba(16, 185, 129, 0.6)"
      ],
      borderColor: "rgba(255, 255, 255, 0.1)",
      borderWidth: 2,
    }]
  };

  const activityChartData = {
    labels: (data.weekly || []).map((w: any) => w.day),
    datasets: [{
      label: "Brainstorming Sessions",
      data: (data.weekly || []).map((w: any) => w.count),
      backgroundColor: "rgba(124, 58, 237, 0.8)",
      borderRadius: 10,
    }]
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: "bottom" as const,
        labels: { color: "#9ca3af", font: { size: 10 } }
      }
    }
  };

  const stats = [
    { label: "Total Generations", value: data.total_generations || 0, icon: Sparkles, color: "text-violet-400" },
    { label: "Bookmarked Ideas", value: data.total_bookmarks || 0, icon: Bookmark, color: "text-cyan-400" },
    { label: "AI Confidence Avg", value: `${Math.round((data.avg_confidence || 0) * 100)}%`, icon: Zap, color: "text-amber-400" },
    { label: "Unique Domains", value: (data.domains || []).length, icon: Activity, color: "text-fuchsia-400" }
  ];

  return (
    <div className="container mx-auto px-4 py-12 max-w-6xl">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-12">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3">
            <LayoutDashboard className="w-8 h-8 text-cyan-500" />
            Analytics Dashboard
          </h1>
          <p className="text-gray-400 mt-2">Insights into your academic interest trends and project creation history.</p>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
        {stats.map((stat, idx) => (
          <motion.div 
            key={stat.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
            className="p-6 rounded-2xl glass border-white/5 flex items-center gap-6"
          >
            <div className={cn("p-4 rounded-xl bg-white/5 border border-white/10", stat.color)}>
              <stat.icon className="w-6 h-6" />
            </div>
            <div>
              <p className="text-gray-500 text-xs font-bold uppercase tracking-widest">{stat.label}</p>
              <h3 className="text-2xl font-bold mt-1">{stat.value}</h3>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        {/* Domain Distribution */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="p-8 rounded-3xl glass border-white/5"
        >
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 rounded-lg bg-violet-500/10 text-violet-400">
               <Activity className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold">Domain Distribution</h2>
          </div>
          <div className="h-64">
            <Doughnut data={domainChartData} options={chartOptions} />
          </div>
          <div className="mt-8 p-4 rounded-xl bg-violet-600/5 border border-violet-500/10 text-xs text-violet-300 flex items-start gap-4">
            <Info className="w-4 h-4 flex-shrink-0" />
            <p>You seem mostly interested in <b>{data.domains?.[0]?.name || "various"}</b> domains. Looking for something new? Try mixed domain generations!</p>
          </div>
        </motion.div>

        {/* Weekly Activity */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="p-8 rounded-3xl glass border-white/5"
        >
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400">
               <Sparkles className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold">Activity Trend (7 Days)</h2>
          </div>
          <div className="h-64">
            <Bar 
              data={activityChartData} 
              options={{
                ...chartOptions,
                scales: {
                  y: { grid: { color: "rgba(255,255,255,0.05)" }, ticks: { color: "#4b5563" } },
                  x: { grid: { display: false }, ticks: { color: "#4b5563" } }
                }
              }} 
            />
          </div>
        </motion.div>
      </div>

      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4 }}
        className="mt-12 p-8 rounded-3xl glass border-white/5 text-center"
      >
        <h3 className="text-lg font-bold mb-2">Growth Streak: {data.streak || 0} Days</h3>
        <p className="text-gray-500 text-sm max-w-lg mx-auto">
          Academic excellence is built through consistent curiosity. Keep generating and saving ideas to fuel your portfolio.
        </p>
      </motion.div>
    </div>
  );
}
