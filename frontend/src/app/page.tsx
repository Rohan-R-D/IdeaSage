import Link from "next/link";
import { ArrowRight, Sparkles, FolderKanban, Zap } from "lucide-react";

export default function Home() {
  return (
    <div className="flex flex-col min-h-screen bg-[#0A0F1E] text-white">
      {/* Hero Section */}
      <section className="relative flex-1 flex flex-col items-center justify-center text-center px-4 py-24 overflow-hidden">
        {/* Background glow effects */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-violet-600/20 rounded-full blur-[120px] -z-10" />
        <div className="absolute top-0 right-0 w-[400px] h-[400px] bg-cyan-500/10 rounded-full blur-[100px] -z-10" />

        <div className="inline-flex items-center gap-2 px-3 py-1 mb-6 rounded-full glass text-sm font-medium text-violet-300">
          <Sparkles className="w-4 h-4" />
          <span>Powered by Gemini & Ollama</span>
        </div>

        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-8">
          From <span className="text-gray-400 line-through">Idea Zero</span> to{" "}
          <br className="hidden md:block" />
          <span className="text-gradient">Project Hero</span>
        </h1>

        <p className="max-w-2xl text-lg md:text-xl text-gray-400 mb-10 leading-relaxed">
          Struggling to find the perfect academic project? SmartSage uses advanced AI
          to generate innovative, unique, and feasible project ideas tailored entirely to your skills.
        </p>

        <div className="flex flex-col sm:flex-row gap-4">
          <Link
            href="/generate"
            className="inline-flex items-center justify-center gap-2 px-8 py-4 rounded-full bg-violet-600 hover:bg-violet-700 text-white font-semibold transition-all hover:scale-105 active:scale-95 shadow-[0_0_30px_-5px_var(--color-violet-600)]"
          >
            Generate Project Ideas
            <ArrowRight className="w-5 h-5" />
          </Link>
          <Link
            href="/history"
            className="inline-flex items-center justify-center px-8 py-4 rounded-full glass hover:bg-white/10 text-white font-semibold transition-all"
          >
            View History
          </Link>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 bg-black/40 border-t border-white/5">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-16">Why SmartSage?</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="p-8 rounded-2xl glass hover:-translate-y-2 transition-transform duration-300">
              <div className="w-12 h-12 rounded-xl bg-violet-500/20 text-violet-400 border border-violet-500/30 flex items-center justify-center mb-6">
                <Sparkles className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-bold mb-3">AI-Powered Ideas</h3>
              <p className="text-gray-400 leading-relaxed">
                Get unique project recommendations based on your exact skill set, desired difficulty, and team size.
              </p>
            </div>
            
            <div className="p-8 rounded-2xl glass hover:-translate-y-2 transition-transform duration-300">
              <div className="w-12 h-12 rounded-xl bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 flex items-center justify-center mb-6">
                <FolderKanban className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-bold mb-3">Structured Planning</h3>
              <p className="text-gray-400 leading-relaxed">
                Detailed architecture, workflow steps, timeline estimates, and file structures to jumpstart development.
              </p>
            </div>

            <div className="p-8 rounded-2xl glass hover:-translate-y-2 transition-transform duration-300">
              <div className="w-12 h-12 rounded-xl bg-fuchsia-500/20 text-fuchsia-400 border border-fuchsia-500/30 flex items-center justify-center mb-6">
                <Zap className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-bold mb-3">Flexible Models</h3>
              <p className="text-gray-400 leading-relaxed">
                Choose between lightning-fast cloud generation with Gemini, or completely private local generation via Ollama.
              </p>
            </div>
          </div>
        </div>
      </section>

      <footer className="border-t border-white/10 py-8 text-center text-gray-500">
        <p>© 2026 SmartSage AI. All rights reserved.</p>
      </footer>
    </div>
  );
}
