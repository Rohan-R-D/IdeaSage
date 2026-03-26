"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, ArrowRight, ArrowLeft, Bot, Zap, Globe, Cpu, ChevronRight, Loader2 } from "lucide-react";
import api from "@/lib/api";
import { cn, getErrorMessage } from "@/lib/utils";

const DOMAINS = [
  "AI", "Machine Learning", "Data Science", "Web Development", 
  "App Development", "DevOps", "Cyber Security", "Blockchain", 
  "IoT", "Robotics", "Electronics", "Electrical", "Mechanical", 
  "Aeronautical", "Civil", "Biotechnology"
];

const PROJECT_TYPES = ["Mini Project", "Major Project", "Hackathon Project", "Research Project", "Startup Prototype"];
const DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"];

export default function GeneratePage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [formData, setFormData] = useState({
    domain: "",
    skills: [] as string[],
    duration: "12 weeks",
    team_size: 3,
    difficulty: "Intermediate",
    project_type: "Major Project",
    num_ideas: 5,
    model: "gemini",
    ollama_model: "llama3"
  });

  const [skillInput, setSkillInput] = useState("");

  useEffect(() => {
    // Check auth
    if (!localStorage.getItem("token")) {
      router.push("/login");
    }
  }, [router]);

  const toggleDomain = (domain: string) => {
    setFormData(prev => ({
      ...prev,
      domain: prev.domain.includes(domain) 
        ? prev.domain.split(" + ").filter(d => d !== domain).join(" + ")
        : prev.domain ? `${prev.domain} + ${domain}` : domain
    }));
  };

  const addSkill = () => {
    if (skillInput.trim() && !formData.skills.includes(skillInput.trim())) {
      setFormData(prev => ({ ...prev, skills: [...prev.skills, skillInput.trim()] }));
      setSkillInput("");
    }
  };

  const removeSkill = (skill: string) => {
    setFormData(prev => ({ ...prev, skills: prev.skills.filter(s => s !== skill) }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.post("/projects/generate", formData);
      // Redirect to results page with the project session ID
      router.push(`/results/${res.data.id}`);
    } catch (err: any) {
      setError(getErrorMessage(err));
      setLoading(false);
    }
  };

  const nextStep = () => setStep(prev => Math.min(prev + 1, 3));
  const prevStep = () => setStep(prev => Math.max(prev - 1, 1));

  return (
    <div className="flex-1 container mx-auto px-4 py-12 max-w-4xl">
      {/* Progress Header */}
      <div className="mb-12">
        <div className="flex items-center justify-between mb-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="flex flex-col items-center gap-2">
              <div className={cn(
                "w-10 h-10 rounded-full flex items-center justify-center font-bold transition-all duration-500",
                step >= i ? "bg-violet-600 text-white shadow-[0_0_15px_var(--color-violet-600)]" : "bg-white/5 text-gray-500 border border-white/10"
              )}>
                {i}
              </div>
              <span className={cn("text-xs font-medium", step >= i ? "text-violet-400" : "text-gray-600")}>
                {i === 1 ? "Skills & Domains" : i === 2 ? "Specifications" : "AI Settings"}
              </span>
            </div>
          ))}
          {/* Progress Line */}
          <div className="absolute top-[calc(3rem+48px)] left-1/2 -translate-x-1/2 w-[70%] h-[1px] bg-white/5 -z-10 hidden md:block" />
        </div>
      </div>

      <div className="glass p-8 md:p-12 rounded-3xl relative overflow-hidden">
        {loading && (
          <div className="absolute inset-0 bg-black/80 backdrop-blur-sm z-50 flex flex-col items-center justify-center text-center p-8">
            <Loader2 className="w-16 h-16 text-violet-500 animate-spin mb-6" />
            <h2 className="text-2xl font-bold mb-2">Generating Innovation...</h2>
            <p className="text-gray-400 max-w-sm">SmartSage AI is analyzing your skills and brainstorming unique project ideas. This may take a minute.</p>
          </div>
        )}

        <AnimatePresence mode="wait">
          {step === 1 && (
            <motion.div
              key="step1"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              className="space-y-8"
            >
              <div>
                <h2 className="text-3xl font-bold mb-2">What's your domain?</h2>
                <p className="text-gray-400">Select one or more fields you're interested in.</p>
              </div>

              <div className="flex flex-wrap gap-2">
                {DOMAINS.map((d) => (
                  <button
                    key={d}
                    onClick={() => toggleDomain(d)}
                    className={cn(
                      "px-4 py-2 rounded-xl text-sm font-medium transition-all border",
                      formData.domain.includes(d)
                        ? "bg-violet-600/20 border-violet-500 text-violet-300"
                        : "bg-white/5 border-white/10 text-gray-400 hover:border-white/30"
                    )}
                  >
                    {d}
                  </button>
                ))}
              </div>

              <div>
                <label className="block text-sm font-medium mb-4 text-gray-300">Selected Path</label>
                <input
                  type="text"
                  value={formData.domain}
                  onChange={(e) => setFormData({ ...formData, domain: e.target.value })}
                  className="w-full bg-black/50 border border-white/10 rounded-xl px-4 py-3 text-violet-300 font-medium outline-none focus:border-violet-500"
                  placeholder="e.g. AI + Cyber Security"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-4 text-gray-300">Your Toolkit (Skills)</label>
                <div className="flex gap-2 mb-4">
                  <input
                    type="text"
                    value={skillInput}
                    onChange={(e) => setSkillInput(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && addSkill()}
                    placeholder="Add a technology..."
                    className="flex-1 bg-black/50 border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-violet-500"
                  />
                  <button onClick={addSkill} className="px-6 py-3 bg-white/5 hover:bg-white/10 rounded-xl border border-white/10 transition-colors">
                    Add
                  </button>
                </div>
                <div className="flex flex-wrap gap-2">
                  {formData.skills.map((s) => (
                    <span key={s} className="bg-white/5 border border-white/10 px-3 py-1.5 rounded-full text-sm flex items-center gap-2">
                      {s}
                      <X className="w-3 h-3 cursor-pointer hover:text-red-400" onClick={() => removeSkill(s)} />
                    </span>
                  ))}
                </div>
              </div>
            </motion.div>
          )}

          {step === 2 && (
            <motion.div
              key="step2"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              className="space-y-8"
            >
              <div>
                <h2 className="text-3xl font-bold mb-2">Project Specs</h2>
                <p className="text-gray-400">Tell us about the project constraints.</p>
              </div>

              <div className="grid md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium mb-2">Project Type</label>
                  <select
                    value={formData.project_type}
                    onChange={(e) => setFormData({ ...formData, project_type: e.target.value })}
                    className="w-full bg-black/50 border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-violet-500 appearance-none"
                  >
                    {PROJECT_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Difficulty</label>
                  <select
                    value={formData.difficulty}
                    onChange={(e) => setFormData({ ...formData, difficulty: e.target.value })}
                    className="w-full bg-black/50 border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-violet-500 appearance-none"
                  >
                    {DIFFICULTIES.map(d => <option key={d} value={d}>{d}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Duration (e.g. 12 weeks)</label>
                  <input
                    type="text"
                    value={formData.duration}
                    onChange={(e) => setFormData({ ...formData, duration: e.target.value })}
                    className="w-full bg-black/50 border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-violet-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Team Size</label>
                  <input
                    type="number"
                    value={formData.team_size}
                    onChange={(e) => setFormData({ ...formData, team_size: parseInt(e.target.value) })}
                    className="w-full bg-black/50 border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-violet-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Number of Ideas (3-10)</label>
                <input
                  type="range"
                  min="3"
                  max="10"
                  value={formData.num_ideas}
                  onChange={(e) => setFormData({ ...formData, num_ideas: parseInt(e.target.value) })}
                  className="w-full accent-violet-500"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>3 ideas</span>
                  <span className="text-violet-400 font-bold">{formData.num_ideas} ideas</span>
                  <span>10 ideas</span>
                </div>
              </div>
            </motion.div>
          )}

          {step === 3 && (
            <motion.div
              key="step3"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              className="space-y-8"
            >
              <div>
                <h2 className="text-3xl font-bold mb-2">Inference Settings</h2>
                <p className="text-gray-400">Choose which AI model should lead the brainstorm.</p>
              </div>

              <div className="grid md:grid-cols-2 gap-4">
                <button
                  onClick={() => setFormData({ ...formData, model: "gemini" })}
                  className={cn(
                    "p-6 rounded-2xl border text-left transition-all",
                    formData.model === "gemini"
                      ? "bg-violet-600/10 border-violet-500 ring-1 ring-violet-500"
                      : "bg-white/5 border-white/10 hover:border-white/30"
                  )}
                >
                  <Zap className="w-8 h-8 text-violet-400 mb-4" />
                  <h3 className="font-bold mb-1">Gemini AI (Cloud)</h3>
                  <p className="text-sm text-gray-500">Fastest results and highest accuracy. Requires internet.</p>
                </button>

                <button
                  onClick={() => setFormData({ ...formData, model: "ollama" })}
                  className={cn(
                    "p-6 rounded-2xl border text-left transition-all",
                    formData.model === "ollama"
                      ? "bg-cyan-600/10 border-cyan-500 ring-1 ring-cyan-500"
                      : "bg-white/5 border-white/10 hover:border-white/30"
                  )}
                >
                  <Bot className="w-8 h-8 text-cyan-400 mb-4" />
                  <h3 className="font-bold mb-1">Ollama (Local)</h3>
                  <p className="text-sm text-gray-500">Run models privately on your machine. No cloud costs.</p>
                </button>
              </div>

              {formData.model === "ollama" && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  className="p-6 rounded-2xl bg-cyan-900/10 border border-cyan-500/20"
                >
                  <label className="block text-sm font-medium mb-2">Model Version</label>
                  <select
                    value={formData.ollama_model}
                    onChange={(e) => setFormData({ ...formData, ollama_model: e.target.value })}
                    className="w-full bg-black/50 border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-cyan-500 appearance-none"
                  >
                    <option value="llama3">Llama 3 (Balanced)</option>
                    <option value="mistral">Mistral (Precise)</option>
                    <option value="phi3">Phi 3 (Fast/Small)</option>
                  </select>
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        <div className="flex items-center justify-between mt-12 pt-8 border-t border-white/10">
          <button
            onClick={prevStep}
            disabled={step === 1 || loading}
            className={cn(
              "flex items-center gap-2 text-gray-400 hover:text-white transition-colors disabled:opacity-0",
            )}
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>

          {step < 3 ? (
            <button
              onClick={nextStep}
              className="bg-white text-black px-8 py-3 rounded-xl font-bold hover:bg-gray-200 transition-all flex items-center gap-2"
            >
              Continue
              <ChevronRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={handleSubmit}
              className="bg-violet-600 text-white px-10 py-3 rounded-xl font-bold hover:bg-violet-700 transition-all flex items-center gap-2 shadow-[0_0_20px_var(--color-violet-600)]"
            >
              Start Brainstorming
              <Sparkles className="w-4 h-4" />
            </button>
          )}
        </div>

        {error && <p className="text-red-400 text-sm mt-4 text-center">{error}</p>}
      </div>
    </div>
  );
}

function X(props: any) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M18 6 6 18" />
      <path d="m6 6 12 12" />
    </svg>
  );
}
