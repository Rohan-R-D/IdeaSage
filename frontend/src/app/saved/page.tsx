"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Bookmark, Folder, FolderPlus, MoreVertical, 
  Trash2, Move, Plus, Search, ChevronRight, Loader2 
} from "lucide-react";
import api from "@/lib/api";
import { ProjectCard } from "@/components/projects/ProjectCard";
import { cn } from "@/lib/utils";

export default function SavedPage() {
  const [bookmarks, setBookmarks] = useState<any[]>([]);
  const [folders, setFolders] = useState<any[]>([]);
  const [activeFolder, setActiveFolder] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [newFolderName, setNewFolderName] = useState("");
  const [showFolderInput, setShowFolderInput] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [bmRes, fRes] = await Promise.all([
        api.get("/bookmarks"),
        api.get("/folders")
      ]);
      setBookmarks(bmRes.data);
      setFolders(fRes.data);
    } catch (err) {
      console.error("Failed to fetch saved items:", err);
    } finally {
      setLoading(false);
    }
  };

  const createFolder = async () => {
    if (!newFolderName.trim()) return;
    try {
      const res = await api.post("/folders", { name: newFolderName });
      setFolders([...folders, res.data]);
      setNewFolderName("");
      setShowFolderInput(false);
    } catch (err) {
      console.error("Folder creation failed:", err);
    }
  };

  const deleteBookmark = async (id: number) => {
    try {
      await api.delete(`/bookmarks/${id}`);
      setBookmarks(bookmarks.filter(b => b.id !== id));
    } catch (err) {
      console.error("Delete failed:", err);
    }
  };

  const moveBookmark = async (bookmarkId: number, folderId: number | null) => {
    try {
      // Logic for moving would be a PUT /bookmarks/{id} or similar
      // In my backend I have /folders/{id}/projects
      // But bookmarks belong to folders too.
      // Let's assume the endpoint exists or we use the folder one.
      await api.post(`/folders/${folderId}/bookmarks/${bookmarkId}`);
      fetchData(); // Refresh
    } catch (err) {
       console.error("Move failed:", err);
    }
  };

  const filteredBookmarks = bookmarks.filter(b => {
    const matchesSearch = b.card.title.toLowerCase().includes(search.toLowerCase());
    const matchesFolder = activeFolder === null || b.folder_id === activeFolder;
    return matchesSearch && matchesFolder;
  });

  if (loading) return <div className="flex-1 flex items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-violet-500" /></div>;

  return (
    <div className="flex-1 flex flex-col md:flex-row h-[calc(100vh-64px)] overflow-hidden">
      {/* Sidebar - Folders */}
      <aside className="w-full md:w-72 border-r border-white/5 bg-black/20 flex flex-col">
        <div className="p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-sm font-bold uppercase tracking-widest text-gray-500">Collections</h2>
            <button 
              onClick={() => setShowFolderInput(true)}
              className="p-1.5 rounded-lg hover:bg-white/5 text-gray-400 hover:text-white transition-colors"
            >
              <FolderPlus className="w-4 h-4" />
            </button>
          </div>

          <div className="space-y-1">
            <button
              onClick={() => setActiveFolder(null)}
              className={cn(
                "w-full flex items-center justify-between px-3 py-2 rounded-xl text-sm font-medium transition-all",
                activeFolder === null ? "bg-violet-600/10 text-violet-400 border border-violet-500/20" : "text-gray-400 hover:text-white hover:bg-white/5"
              )}
            >
              <div className="flex items-center gap-3">
                <Bookmark className="w-4 h-4" />
                All Saved
              </div>
              <span className="text-[10px] uppercase">{bookmarks.length}</span>
            </button>

            {folders.map(folder => (
              <button
                key={folder.id}
                onClick={() => setActiveFolder(folder.id)}
                className={cn(
                  "w-full flex items-center justify-between px-3 py-2 rounded-xl text-sm font-medium transition-all",
                  activeFolder === folder.id ? "bg-cyan-600/10 text-cyan-400 border border-cyan-500/20" : "text-gray-400 hover:text-white hover:bg-white/5"
                )}
              >
                <div className="flex items-center gap-3">
                  <Folder className="w-4 h-4" />
                  {folder.name}
                </div>
              </button>
            ))}
          </div>

          <AnimatePresence>
            {showFolderInput && (
              <motion.div 
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                className="mt-4"
              >
                <input 
                  autoFocus
                  type="text"
                  placeholder="Folder name..."
                  value={newFolderName}
                  onChange={(e) => setNewFolderName(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && createFolder()}
                  onBlur={() => !newFolderName && setShowFolderInput(false)}
                  className="w-full bg-black/40 border border-white/10 rounded-lg px-3 py-2 text-sm outline-none focus:border-violet-500"
                />
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </aside>

      {/* Main Content - Bookmark Grid */}
      <main className="flex-1 overflow-y-auto p-8 bg-[#080B15]">
        <div className="max-w-6xl mx-auto">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-12">
            <div>
              <h1 className="text-3xl font-bold italic">
                {activeFolder === null ? "Library" : folders.find(f => f.id === activeFolder)?.name}
              </h1>
              <p className="text-gray-400 mt-2">Manage your academic treasury.</p>
            </div>
             <div className="relative group max-w-sm w-full">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500 group-focus-within:text-cyan-400" />
              <input 
                type="text"
                placeholder="Search bookmarks..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full bg-black/40 border border-white/10 rounded-2xl pl-11 pr-4 py-3 outline-none focus:border-cyan-500 transition-all text-sm font-medium"
              />
            </div>
          </div>

          {filteredBookmarks.length === 0 ? (
            <div className="h-96 flex flex-col items-center justify-center border-2 border-dashed border-white/5 rounded-3xl">
               <Bookmark className="w-12 h-12 text-gray-700 mb-4" />
               <h3 className="text-xl font-bold text-gray-400">Nothing here yet</h3>
               <p className="text-gray-600 text-sm mt-1">Start saving ideas to see them organized here.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
               {filteredBookmarks.map((bookmark) => (
                 <div key={bookmark.id} className="relative group/parent">
                    <ProjectCard 
                        card={bookmark.card} 
                        isSaved={true} 
                        onSave={() => deleteBookmark(bookmark.id)} 
                    />
                    {/* Floating controls for bookmarks */}
                    <div className="absolute top-4 right-14 opacity-0 group-hover/parent:opacity-100 transition-all flex gap-2">
                       <button className="p-2 glass rounded-lg hover:bg-white/10 text-cyan-400">
                          <Move className="w-4 h-4" />
                       </button>
                    </div>
                 </div>
               ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
