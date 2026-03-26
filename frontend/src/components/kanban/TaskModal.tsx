import { useState } from "react";
import { X, CheckCircle2, Circle, Loader2, Sparkles, Clock, Trash2 } from "lucide-react";
import api from "@/lib/api";
import { getErrorMessage } from "@/lib/utils";

type Subtask = {
  id: number;
  title: string;
  is_completed: boolean;
};

type Task = {
  id: number;
  task_name: string;
  project_id: number;
  status: string;
  priority: string;
  due_date: string | null;
  progress: number;
  notes: string | null;
  created_at: string;
  subtasks: Subtask[];
};

interface TaskModalProps {
  task: Task;
  onClose: () => void;
  onUpdate: () => void;
}

export function TaskModal({ task, onClose, onUpdate }: TaskModalProps) {
  const [loadingAI, setLoadingAI] = useState(false);
  const [newSubtask, setNewSubtask] = useState("");
  const [error, setError] = useState("");
  const [priority, setPriority] = useState(task.priority);
  const [dueDate, setDueDate] = useState(task.due_date ? task.due_date.split("T")[0] : "");

  const handleGenerateAI = async () => {
    setLoadingAI(true);
    setError("");
    try {
      await api.post(`/kanban/${task.id}/generate-subtasks`);
      onUpdate();
    } catch (err) {
      setError(getErrorMessage(err) || "Failed to generate AI tasks.");
    } finally {
      setLoadingAI(false);
    }
  };

  const handleToggleSubtask = async (subtask: Subtask) => {
    try {
      await api.put(`/kanban/subtasks/${subtask.id}`, {
        is_completed: !subtask.is_completed,
      });
      onUpdate();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteSubtask = async (subtaskId: number) => {
    try {
      await api.delete(`/kanban/subtasks/${subtaskId}`);
      onUpdate();
    } catch (err) {
      console.error(err);
    }
  };

  const handleAddSubtask = async () => {
    if (!newSubtask.trim()) return;
    try {
      await api.post(`/kanban/${task.id}/subtasks`, { title: newSubtask });
      setNewSubtask("");
      onUpdate();
    } catch (err) {
      console.error(err);
    }
  };

  const updateDetails = async (field: string, value: string) => {
    try {
      await api.put(`/kanban/${task.id}/details`, {
        [field]: value || null
      });
      onUpdate();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteParentTask = async () => {
    if (!confirm("Are you sure you want to delete this specific task?")) return;
    try {
      await api.delete(`/kanban/${task.id}`);
      onClose();
      onUpdate();
    } catch (err) {
      setError("Failed to delete the task.");
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="bg-gray-900 border border-white/10 w-full max-w-3xl max-h-[90vh] rounded-2xl flex flex-col shadow-2xl overflow-hidden glass">
        
        {/* Header */}
        <div className="p-6 border-b border-white/10 flex justify-between items-start bg-black/20">
          <div>
            <div className="text-xs text-gray-400 font-medium mb-2 flex gap-4">
              <span>Added: {new Date(task.created_at).toLocaleDateString()}</span>
              {task.due_date && (
                <span className="flex items-center gap-1 text-red-400">
                  <Clock className="w-3 h-3" /> Due: {new Date(task.due_date).toLocaleDateString()}
                </span>
              )}
            </div>
            <h2 className="text-2xl font-bold text-white">{task.task_name}</h2>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={handleDeleteParentTask} className="p-2 bg-red-500/10 hover:bg-red-500/20 text-red-400 rounded-xl transition-colors" title="Delete Task">
              <Trash2 className="w-5 h-5" />
            </button>
            <button onClick={onClose} className="p-2 hover:bg-white/10 rounded-xl transition-colors text-gray-400 hover:text-white" title="Close">
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto flex-1 flex flex-col md:flex-row gap-8">
          
          {/* Main Left Column: Subtasks */}
          <div className="flex-1 space-y-6">
            <div>
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-bold text-lg text-white">Subtasks</h3>
                {task.subtasks.length === 0 && (
                  <button
                    onClick={handleGenerateAI}
                    disabled={loadingAI}
                    className="flex items-center gap-2 text-sm bg-violet-600 hover:bg-violet-700 text-white px-3 py-1.5 rounded-lg transition-colors font-medium disabled:opacity-50"
                  >
                    {loadingAI ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                    Build with AI
                  </button>
                )}
              </div>
              
              {error && <div className="text-red-400 text-sm mb-4">{error}</div>}

              {/* Progress Bar */}
              <div className="mb-4">
                 <div className="flex justify-between text-xs text-gray-400 mb-1">
                    <span>Progress</span>
                    <span>{task.progress}%</span>
                 </div>
                 <div className="w-full bg-white/5 h-2 rounded-full overflow-hidden">
                    <div 
                      className="bg-gradient-to-r from-violet-500 to-cyan-500 h-full transition-all duration-500"
                      style={{ width: `${task.progress}%` }}
                    />
                 </div>
              </div>

              {/* List */}
              <div className="space-y-2">
                {task.subtasks.map(st => (
                  <div key={st.id} className="group border border-white/5 bg-black/20 hover:bg-black/40 rounded-xl p-3 flex items-center gap-3 transition-colors">
                    <button onClick={() => handleToggleSubtask(st)} className="text-gray-400 hover:text-cyan-400 transition-colors">
                      {st.is_completed ? <CheckCircle2 className="w-5 h-5 text-cyan-400" /> : <Circle className="w-5 h-5" />}
                    </button>
                    <span className={`text-sm flex-1 ${st.is_completed ? "text-gray-500 line-through" : "text-gray-200"}`}>
                      {st.title}
                    </span>
                    <button onClick={() => handleDeleteSubtask(st.id)} className="opacity-0 group-hover:opacity-100 text-gray-500 hover:text-red-400 transition-all p-1">
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>

              {/* Add Manual Subtask */}
              <div className="mt-4 flex gap-2">
                 <input 
                   type="text" 
                   value={newSubtask}
                   onChange={e => setNewSubtask(e.target.value)}
                   onKeyDown={e => e.key === "Enter" && handleAddSubtask()}
                   placeholder="Add a new subtask..."
                   className="flex-1 bg-black/40 border border-white/10 rounded-xl px-4 py-2 text-sm outline-none focus:border-violet-500 transition-colors"
                 />
                 <button onClick={handleAddSubtask} className="bg-white/10 hover:bg-white/20 px-4 py-2 rounded-xl text-sm font-medium transition-colors">
                   Add
                 </button>
              </div>
            </div>
          </div>

          {/* Right Column: Settings */}
          <div className="w-full md:w-64 space-y-6">
            <div>
              <label className="block text-xs font-bold text-gray-400 uppercase tracking-wider mb-2">Priority</label>
              <select 
                value={priority} 
                onChange={e => {
                  setPriority(e.target.value);
                  updateDetails("priority", e.target.value);
                }}
                className="w-full bg-black/40 border border-white/10 rounded-xl px-3 py-2 text-sm outline-none focus:border-violet-500 appearance-none text-white"
              >
                <option value="low">🟡 Low Priority</option>
                <option value="medium">🟠 Medium Priority</option>
                <option value="high">🔴 High Priority</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-gray-400 uppercase tracking-wider mb-2">Due Date</label>
              <input 
                type="date"
                value={dueDate}
                onChange={e => {
                  setDueDate(e.target.value);
                  // appending time to meet datetime schema if needed, but schema uses Date parsing
                  updateDetails("due_date", e.target.value ? new Date(e.target.value).toISOString() : "");
                }}
                className="w-full bg-black/40 border border-white/10 rounded-xl px-3 py-2 text-sm outline-none focus:border-violet-500 text-white [color-scheme:dark]"
              />
            </div>
            
            <div>
               <a 
                 href={`/projects/${task.project_id}`} 
                 target="_blank" 
                 rel="noreferrer"
                 className="block text-center w-full bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl px-4 py-2.5 text-sm font-medium transition-colors"
               >
                 View Full AI Project
               </a>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
