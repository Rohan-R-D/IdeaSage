"use client";

import { useEffect, useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { Plus, X, Save, Github, Linkedin, Twitter, Settings, Camera, Edit2, ImageIcon, Loader2 } from "lucide-react";
import api from "@/lib/api";
import { getErrorMessage } from "@/lib/utils";
import GithubHeatmap from "@/components/profile/GithubHeatmap";

// Massive 25-color premium palette
const HEADER_COLORS = [
  // Solid Colors
  { label: 'Orange', class: 'bg-orange-500' },
  { label: 'Coral', class: 'bg-rose-400' },
  { label: 'Pink', class: 'bg-pink-500' },
  { label: 'Red', class: 'bg-red-500' },
  { label: 'Purple', class: 'bg-purple-600' },
  { label: 'Indigo', class: 'bg-indigo-600' },
  { label: 'Blue', class: 'bg-blue-600' },
  { label: 'Sky', class: 'bg-sky-400' },
  { label: 'Cyan', class: 'bg-cyan-500' },
  { label: 'Teal', class: 'bg-teal-500' },
  { label: 'Green', class: 'bg-emerald-500' },
  { label: 'Lime', class: 'bg-lime-500' },
  { label: 'Yellow', class: 'bg-yellow-400' },
  { label: 'Amber', class: 'bg-amber-500' },
  { label: 'Gray', class: 'bg-slate-500' },

  // Gradients
  { label: 'Org → Pnk', class: 'bg-gradient-to-r from-orange-400 to-pink-500' },
  { label: 'Pnk → Red', class: 'bg-gradient-to-r from-pink-500 to-red-500' },
  { label: 'Red → Prp', class: 'bg-gradient-to-r from-red-500 to-purple-600' },
  { label: 'Prp → Blu', class: 'bg-gradient-to-r from-purple-600 to-blue-600' },
  { label: 'Blu → Cyn', class: 'bg-gradient-to-r from-blue-600 to-cyan-400' },
  { label: 'Cyn → Grn', class: 'bg-gradient-to-r from-cyan-400 to-emerald-400' },
  { label: 'Grn → Tel', class: 'bg-gradient-to-r from-emerald-400 to-teal-500' },
  { label: 'Sunset', class: 'bg-gradient-to-r from-rose-400 via-fuchsia-500 to-indigo-500' },
  { label: 'Neon', class: 'bg-gradient-to-r from-fuchsia-500 via-purple-600 to-cyan-500' },
  { label: 'Pastel', class: 'bg-gradient-to-r from-indigo-200 via-purple-200 to-pink-200' },
];

export default function Profile() {
  const router = useRouter();
  const [mounted, setMounted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [uploadingImage, setUploadingImage] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [isEditing, setIsEditing] = useState(false);

  // Full Backend API Profile State
  const [profile, setProfile] = useState({
    name: "",
    email: "",
    bio: "",
    github_username: "",
    academic_year: "",
    experience_level: "Beginner",
    skills: [] as string[],
    domains: [] as string[],
    banner_color: "",
    avatar_url: ""
  });

  const [newSkill, setNewSkill] = useState("");
  const [newDomain, setNewDomain] = useState("");

  // Instant UI states that sync with profile + localstorage
  const [bannerColor, setBannerColor] = useState(HEADER_COLORS[18].class); // Default Prp->Blu
  const [avatarPreview, setAvatarPreview] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    setMounted(true);
    // Instantly hydrate UI from localStorage if returning user
    const savedColor = localStorage.getItem("profileBannerColor");
    if (savedColor) setBannerColor(savedColor);

    const savedAvatar = localStorage.getItem("profileAvatar");
    if (savedAvatar) setAvatarPreview(savedAvatar);

    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const res = await api.get("/users/me");
      const data = res.data;
      
      setProfile({
        name: data.name || "",
        email: data.email || "",
        bio: data.bio || "",
        github_username: data.github_username || "",
        academic_year: data.academic_year || "",
        experience_level: data.experience_level || "Beginner",
        skills: data.skills || [],
        domains: data.domains || [],
        banner_color: data.banner_color || "",
        avatar_url: data.avatar_url || ""
      });

      // Override local UI states if backend gave us real data
      if (data.banner_color) setBannerColor(data.banner_color);
      if (data.avatar_url) setAvatarPreview(data.avatar_url);
    } catch (err) {
      // Allow fallback rendering for dev/preview
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setError("");
    setSuccess("");
    try {
      // Building PUT payload with UI states
      await api.put("/users/me", {
        name: profile.name,
        bio: profile.bio,
        github_username: profile.github_username,
        academic_year: profile.academic_year,
        experience_level: profile.experience_level,
        skills: profile.skills,
        domains: profile.domains,
        banner_color: bannerColor, 
        // Only send URL if it's a real hosted URL (not base64)
        avatar_url: avatarPreview?.startsWith("http") ? avatarPreview : profile.avatar_url
      });
      setSuccess("Profile updated successfully!");
      setIsEditing(false);
      setTimeout(() => setSuccess(""), 3000);
    } catch (err: any) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleColorChange = (colorClass: string) => {
    setBannerColor(colorClass);
    localStorage.setItem("profileBannerColor", colorClass);
  };

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      // 1. Instant local preview for premium UX
      const reader = new FileReader();
      reader.onloadend = () => {
        const base64Data = reader.result as string;
        setAvatarPreview(base64Data);
        localStorage.setItem("profileAvatar", base64Data);
      };
      reader.readAsDataURL(file);

      // 2. Stage 5 Prepared Backend Integration 
      setUploadingImage(true);
      const formData = new FormData();
      formData.append("file", file);

      try {
        const res = await api.post("/upload", formData, {
          headers: { "Content-Type": "multipart/form-data" }
        });
        
        const url = res.data.url || res.data.file_url || res.data.avatar_url;
        if (url) {
           setAvatarPreview(url); 
           setProfile(prev => ({ ...prev, avatar_url: url }));
           localStorage.setItem("profileAvatar", url);
        }
      } catch (err) {
        console.warn("API upload failed, preserving local UI preview.", err);
      } finally {
        setUploadingImage(false);
      }
    }
  };

  const handleRemoveImage = (e: React.MouseEvent) => {
    e.stopPropagation();
    setAvatarPreview(null);
    setProfile(prev => ({ ...prev, avatar_url: "" }));
    localStorage.removeItem("profileAvatar");
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const addSkill = () => {
    if (newSkill.trim() && !profile.skills.includes(newSkill.trim())) {
      setProfile({ ...profile, skills: [...profile.skills, newSkill.trim()] });
      setNewSkill("");
    }
  };

  const removeSkill = (skill: string) => {
    setProfile({ ...profile, skills: profile.skills.filter((s) => s !== skill) });
  };

  const addDomain = () => {
    if (newDomain.trim() && !profile.domains.includes(newDomain.trim())) {
      setProfile({ ...profile, domains: [...profile.domains, newDomain.trim()] });
      setNewDomain("");
    }
  };

  const removeDomain = (domain: string) => {
    setProfile({ ...profile, domains: profile.domains.filter((d) => d !== domain) });
  };

  if (!mounted || loading) return <div className="min-h-screen bg-[#0A192F] flex items-center justify-center text-white"><Loader2 className="w-8 h-8 animate-spin" /></div>;

  return (
    <div className="min-h-screen bg-[linear-gradient(to_bottom_right,#000000_0%,#0A192F_40%,#4C1D95_80%,#7DD3FC_100%)] pb-24 text-gray-200 font-sans tracking-wide">
      <div className="container mx-auto px-4 pt-12 max-w-7xl">
        
        {/* Banner Section */}
        <div className={`relative w-full h-48 sm:h-64 rounded-[2rem] ${bannerColor} shadow-[0_0_50px_rgba(0,0,0,0.4)] mb-8 overflow-visible transition-all duration-700 ease-in-out`}>
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.25)_0%,transparent_70%)] rounded-[2rem] mix-blend-overlay pointer-events-none"></div>
          
          {/* Advanced Color Picker Palette Floating Card */}
          <div className="absolute top-4 right-4 bg-black/60 backdrop-blur-2xl p-4 flex flex-col gap-3 rounded-2xl border border-white/10 shadow-2xl z-20 hidden lg:flex hover:bg-black/80 transition-colors duration-300">
            <div className="flex justify-between items-center text-xs text-white uppercase tracking-widest font-bold">
              <span>Theme Toolkit</span>
            </div>
            <div className="grid grid-cols-5 gap-2.5 max-w-[200px]">
              {HEADER_COLORS.map((color, idx) => (
                <button
                  key={idx}
                  onClick={() => handleColorChange(color.class)}
                  title={color.label}
                  className={`w-[26px] h-[26px] rounded-full border-2 transition-all duration-300 ${bannerColor === color.class ? 'border-white scale-125 shadow-[0_0_15px_rgba(255,255,255,0.6)] z-10' : 'border-black/50 opacity-80 hover:opacity-100 hover:scale-[1.15] hover:border-white/50'} ${color.class}`}
                />
              ))}
            </div>
          </div>
        </div>

        {/* Main 2-Col Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
           
           {/* LEFT COLUMN: Advanced Profile Card */}
           <div className="lg:col-span-4 flex flex-col items-center">
              <div className="relative -mt-24 sm:-mt-28 bg-[linear-gradient(to_top,rgba(10,10,20,0.95)_10%,rgba(10,10,20,0.2)_100%)] backdrop-blur-xl border border-white/10 rounded-[2rem] p-8 w-full flex flex-col items-center shadow-2xl z-10 hover:shadow-[0_0_30px_rgba(255,255,255,0.05)] transition-shadow">
                 
                 {/* Empty State / Image Upload Container */}
                 <div className="relative group cursor-pointer" onClick={() => fileInputRef.current?.click()}>
                    <div className={`w-40 h-40 sm:w-48 sm:h-48 rounded-full shadow-2xl overflow-hidden bg-gray-950/80 pointer-events-auto transition-transform duration-300 hover:scale-[1.03] flex items-center justify-center flex-col text-center ${avatarPreview ? 'border-[3px] border-white/10' : 'border-2 border-dashed border-gray-600 hover:border-indigo-400'}`}>
                      {avatarPreview ? (
                        <>
                          <img src={avatarPreview} alt="User Avatar" className={`w-full h-full object-cover transition-opacity duration-300 group-hover:opacity-60 ${uploadingImage ? 'opacity-30 blur-sm' : ''}`} />
                          {uploadingImage ? (
                             <div className="absolute inset-[6px] flex flex-col items-center justify-center rounded-full"><Loader2 className="w-8 h-8 text-white animate-spin" /></div>
                          ) : (
                             <div className="absolute inset-[6px] bg-black/50 opacity-0 group-hover:opacity-100 flex flex-col items-center justify-center rounded-full transition-all duration-300">
                                <Camera className="w-8 h-8 text-white mb-1" />
                                <span className="text-[10px] font-semibold text-white tracking-widest uppercase shadow-sm">Change</span>
                             </div>
                          )}
                        </>
                      ) : (
                        <>
                          <ImageIcon className="w-10 h-10 text-gray-500 mb-2 transition-transform duration-300 group-hover:-translate-y-1 group-hover:text-indigo-400" />
                          <span className="text-xs font-semibold text-gray-500 tracking-widest uppercase leading-tight group-hover:text-indigo-400">Upload<br/>Image</span>
                        </>
                      )}
                    </div>
                 </div>
                 <input type="file" ref={fileInputRef} onChange={handleImageUpload} accept="image/*" className="hidden" />
                 
                 {avatarPreview && !uploadingImage && (
                   <button 
                     onClick={handleRemoveImage} 
                     className="mt-5 text-[10px] text-red-500/80 bg-red-500/5 hover:bg-red-500/20 px-4 py-1.5 rounded-full hover:text-red-400 transition-colors uppercase tracking-widest font-bold flex items-center gap-1.5 border border-red-500/10"
                   >
                     <X className="w-3 h-3" /> Remove Image
                   </button>
                 )}
                 
                 {/* User Info */}
                 <h1 className="mt-8 text-3xl font-extrabold text-white text-center tracking-tight">{profile.name || "Set Your Name"}</h1>
                 <p className="text-indigo-400 mt-2 text-xs font-bold tracking-[0.2em] text-center uppercase">{profile.experience_level} • {profile.academic_year || "Unknown Year"}</p>
                 
                 {/* Bio Section attached to Left Card */}
                 <p className="text-gray-400 mt-5 text-center text-sm leading-relaxed px-2 line-clamp-4 font-light">
                   {profile.bio || "No bio provided. Click 'Edit Profile' to add a short biography introducing yourself to the community."}
                 </p>

                 <div className="w-full h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent my-8"></div>
                 
                 {/* Clean Social Media Icons */}
                 <div className="flex gap-4">
                    <a href={profile.github_username ? `https://github.com/${profile.github_username}` : "https://github.com"} target="_blank" rel="noreferrer" className="w-12 h-12 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center hover:bg-white/10 hover:-translate-y-1 transition-all duration-300 shadow-xl group"><Github className="w-5 h-5 text-gray-400 group-hover:text-white transition-colors" /></a>
                    <a href="https://linkedin.com" target="_blank" rel="noreferrer" className="w-12 h-12 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center hover:bg-white/10 hover:-translate-y-1 transition-all duration-300 shadow-xl group"><Linkedin className="w-5 h-5 text-gray-400 group-hover:text-blue-500 transition-colors" /></a>
                    <a href="https://twitter.com" target="_blank" rel="noreferrer" className="w-12 h-12 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center hover:bg-white/10 hover:-translate-y-1 transition-all duration-300 shadow-xl group"><Twitter className="w-5 h-5 text-gray-400 group-hover:text-cyan-400 transition-colors" /></a>
                 </div>
              </div>
           </div>

           {/* RIGHT COLUMN: Bio & Details + Heatmap */}
           <div className="lg:col-span-8 flex flex-col gap-8">
              
              {/* Profile Config section */}
              <div className="bg-black/40 backdrop-blur-2xl border border-white/10 p-8 sm:p-10 rounded-[2rem] shadow-2xl relative z-10 w-full hover:shadow-[0_0_30px_rgba(255,255,255,0.03)] transition-shadow">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-10 border-b border-white/10 pb-6">
                    <div>
                      <h2 className="text-2xl font-extrabold tracking-tight text-white flex items-center gap-3">
                        <Settings className="w-6 h-6 text-indigo-400" />
                        Profile Configuration
                      </h2>
                      <p className="text-gray-400 text-sm mt-1 font-light">Prepare your details for the backend API.</p>
                    </div>
                    
                    <div className="flex items-center gap-3">
                      <button
                        onClick={() => {
                          if (isEditing) fetchProfile();
                          setIsEditing(!isEditing);
                        }}
                        className={`px-6 py-2.5 rounded-full font-bold transition-all flex items-center gap-2 text-sm border ${isEditing ? 'bg-red-500/10 text-red-500 border-red-500/30 hover:bg-red-500/20' : 'bg-white/5 text-white border-white/10 hover:bg-white/10 shadow-lg hover:shadow-xl hover:-translate-y-0.5'}`}
                      >
                        {isEditing ? <X className="w-4 h-4"/> : <Edit2 className="w-4 h-4"/>}
                        {isEditing ? 'Discard' : 'Edit Profile'}
                      </button>

                      {isEditing && (
                        <button
                          onClick={handleSave}
                          disabled={saving}
                          className="px-7 py-2.5 bg-white text-black rounded-full font-bold shadow-[0_0_20px_rgba(255,255,255,0.4)] hover:shadow-[0_0_30px_rgba(255,255,255,0.6)] hover:-translate-y-0.5 disabled:opacity-50 transition-all flex items-center gap-2 text-sm"
                        >
                          {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                          {saving ? "Saving..." : "Save Config"}
                        </button>
                      )}
                    </div>
                  </div>

                  {error && <div className="bg-red-500/10 border border-red-500/50 text-red-400 p-4 rounded-xl mb-8 flex items-center gap-3 text-sm font-medium"><X className="w-5 h-5"/> {error}</div>}
                  {success && <div className="bg-emerald-500/10 border border-emerald-500/50 text-emerald-400 p-4 rounded-xl mb-8 flex items-center gap-3 text-sm font-medium"><div className="w-5 h-5 rounded-full bg-emerald-500 text-black flex justify-center items-center"><svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" /></svg></div>{success}</div>}

                  <div className="grid md:grid-cols-2 gap-x-8 gap-y-6 mb-10">
                    <div className="space-y-2">
                      <label className="text-[11px] font-bold uppercase tracking-widest text-gray-500 ml-2">Full Name</label>
                      <input
                        type="text"
                        value={profile.name}
                        onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                        disabled={!isEditing}
                        className={`w-full rounded-2xl px-5 py-3.5 text-white outline-none transition-all shadow-inner font-medium ${isEditing ? 'bg-black/50 border-white/20 border-2 focus:border-indigo-500' : 'bg-white/5 border-2 border-transparent opacity-80 cursor-default'}`}
                        placeholder={isEditing ? "Enter full name" : "Not set"}
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-[11px] font-bold uppercase tracking-widest text-gray-500 ml-2">Email Address <span className="opacity-50">(Read-only)</span></label>
                      <input
                        type="email"
                        value={profile.email}
                        disabled
                        className="w-full bg-black/20 border-2 border-transparent text-gray-500 rounded-2xl px-5 py-3.5 cursor-not-allowed shadow-inner font-medium"
                      />
                    </div>

                    <div className="space-y-2 md:col-span-2">
                      <label className="text-[11px] font-bold uppercase tracking-widest text-gray-500 ml-2">Short Bio</label>
                      <textarea
                        value={profile.bio}
                        onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
                        disabled={!isEditing}
                        placeholder={isEditing ? "Write a short bio..." : "No bio provided."}
                        className={`w-full rounded-2xl px-5 py-4 text-white outline-none transition-all shadow-inner resize-none h-28 font-medium ${isEditing ? 'bg-black/50 border-white/20 border-2 focus:border-indigo-500' : 'bg-white/5 border-2 border-transparent opacity-80 cursor-default'}`}
                      />
                    </div>

                    <div className="space-y-2 md:col-span-2">
                      <label className="text-[11px] font-bold uppercase tracking-widest text-gray-500 ml-2">GitHub Username</label>
                      <input
                        type="text"
                        value={profile.github_username}
                        onChange={(e) => setProfile({ ...profile, github_username: e.target.value })}
                        disabled={!isEditing}
                        placeholder={isEditing ? "e.g. torvalds" : "No GitHub account connected."}
                        className={`w-full rounded-2xl px-5 py-3.5 text-white outline-none transition-all shadow-inner font-medium ${isEditing ? 'bg-black/50 border-white/20 border-2 focus:border-indigo-500' : 'bg-white/5 border-2 border-transparent opacity-80 cursor-default'}`}
                      />
                    </div>

                    <div className="space-y-2">
                      <label className="text-[11px] font-bold uppercase tracking-widest text-gray-500 ml-2">Academic Year</label>
                      <input
                        type="text"
                        value={profile.academic_year}
                        onChange={(e) => setProfile({ ...profile, academic_year: e.target.value })}
                        disabled={!isEditing}
                        placeholder={isEditing ? "e.g. 3rd Year B.Tech" : "Not specified"}
                        className={`w-full rounded-2xl px-5 py-3.5 text-white outline-none transition-all shadow-inner font-medium ${isEditing ? 'bg-black/50 border-white/20 border-2 focus:border-indigo-500' : 'bg-white/5 border-2 border-transparent opacity-80 cursor-default'}`}
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-[11px] font-bold uppercase tracking-widest text-gray-500 ml-2">Experience Level</label>
                      <select
                        value={profile.experience_level}
                        onChange={(e) => setProfile({ ...profile, experience_level: e.target.value })}
                        disabled={!isEditing}
                        className={`w-full rounded-2xl px-5 py-3.5 text-white outline-none transition-all shadow-inner appearance-none font-medium ${isEditing ? 'bg-black/50 border-white/20 border-2 focus:border-indigo-500 cursor-pointer' : 'bg-white/5 border-2 border-transparent opacity-80 cursor-default'}`}
                      >
                        <option className="bg-gray-900" value="Beginner">Beginner</option>
                        <option className="bg-gray-900" value="Intermediate">Intermediate</option>
                        <option className="bg-gray-900" value="Advanced">Advanced</option>
                      </select>
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-8">
                    <div className={`p-6 rounded-[1.5rem] border-2 transition-colors ${isEditing ? 'bg-black/30 border-white/10' : 'bg-transparent border-transparent px-0'}`}>
                      <label className="block text-[11px] font-bold uppercase tracking-widest text-gray-500 mb-4 ml-1">Interests & Domains</label>
                      
                      {isEditing && (
                        <div className="flex gap-2 mb-6">
                          <input
                            type="text"
                            value={newDomain}
                            onChange={(e) => setNewDomain(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && addDomain()}
                            placeholder="e.g. AI, BlockChain"
                            className="flex-1 bg-black/50 border border-white/20 rounded-xl px-4 py-2.5 text-white outline-none focus:border-cyan-500 shadow-inner text-sm font-medium"
                          />
                          <button
                            onClick={addDomain}
                            className="bg-cyan-500/20 text-cyan-400 hover:bg-cyan-500 hover:text-black px-3 rounded-xl transition-all border border-cyan-500/30 flex items-center justify-center shadow-lg"
                          >
                            <Plus className="w-5 h-5" />
                          </button>
                        </div>
                      )}

                      <div className="flex flex-wrap gap-2.5">
                        {profile.domains.map((domain) => (
                          <span key={domain} className="inline-flex items-center gap-1.5 bg-gradient-to-r from-cyan-950/80 to-blue-900/60 text-cyan-200 px-3.5 py-1.5 rounded-full text-xs font-semibold border border-cyan-700/50 shadow-sm backdrop-blur-sm">
                            {domain}
                            {isEditing && (
                              <button onClick={() => removeDomain(domain)} className="hover:text-white transition-colors ml-1 bg-black/20 rounded-full p-0.5">
                                <X className="w-3 h-3" />
                              </button>
                            )}
                          </span>
                        ))}
                        {profile.domains.length === 0 && <span className="text-gray-600 text-sm italic font-light">No domains added.</span>}
                      </div>
                    </div>

                    <div className={`p-6 rounded-[1.5rem] border-2 transition-colors ${isEditing ? 'bg-black/30 border-white/10' : 'bg-transparent border-transparent px-0'}`}>
                      <label className="block text-[11px] font-bold uppercase tracking-widest text-gray-500 mb-4 ml-1">Technical Skills</label>
                      
                      {isEditing && (
                        <div className="flex gap-2 mb-6">
                          <input
                            type="text"
                            value={newSkill}
                            onChange={(e) => setNewSkill(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && addSkill()}
                            placeholder="e.g. Python, React"
                            className="flex-1 bg-black/50 border border-white/20 rounded-xl px-4 py-2.5 text-white outline-none focus:border-purple-500 shadow-inner text-sm font-medium"
                          />
                          <button
                            onClick={addSkill}
                            className="bg-purple-500/20 text-purple-400 hover:bg-purple-500 hover:text-black px-3 rounded-xl transition-all border border-purple-500/30 flex items-center justify-center shadow-lg"
                          >
                            <Plus className="w-5 h-5" />
                          </button>
                        </div>
                      )}

                      <div className="flex flex-wrap gap-2.5">
                        {profile.skills.map((skill) => (
                          <span key={skill} className="inline-flex items-center gap-1.5 bg-gradient-to-r from-purple-900/80 to-pink-900/60 text-purple-200 px-3.5 py-1.5 rounded-full text-xs font-semibold border border-purple-700/50 shadow-sm backdrop-blur-sm">
                            {skill}
                            {isEditing && (
                              <button onClick={() => removeSkill(skill)} className="hover:text-white transition-colors ml-1 bg-black/20 rounded-full p-0.5">
                                <X className="w-3 h-3" />
                              </button>
                            )}
                          </span>
                        ))}
                         {profile.skills.length === 0 && <span className="text-gray-600 text-sm italic font-light">No skills added.</span>}
                      </div>
                    </div>
                  </div>

              </div>

              {/* Heatmap Section */}
              <div className="bg-black/40 backdrop-blur-2xl border border-white/10 p-8 sm:p-10 rounded-[2rem] shadow-2xl w-full hover:shadow-[0_0_30px_rgba(255,255,255,0.03)] transition-shadow">
                 <GithubHeatmap username={profile.github_username} />
              </div>

           </div>
        </div>
      </div>
    </div>
  );
}
