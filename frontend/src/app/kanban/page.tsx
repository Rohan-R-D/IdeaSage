"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2, Search, Filter, CalendarDays, ExternalLink, CheckSquare, CheckCircle2 } from "lucide-react";
import api from "@/lib/api";
import { getErrorMessage } from "@/lib/utils";
import {
  DndContext,
  closestCorners,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  DragEndEvent,
  DragOverEvent,
  useDroppable
} from "@dnd-kit/core";
import {
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
  useSortable
} from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import { TaskModal } from "@/components/kanban/TaskModal";

type Subtask = { id: number; title: string; is_completed: boolean; };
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

type Board = { todo: Task[]; progress: Task[]; done: Task[]; };

// --- Sortable Card Component ---
function SortableCard({ task, onClick }: { task: Task; onClick: () => void }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: task.id.toString(),
    data: { type: "Task", task }
  });

  const style = { transform: CSS.Transform.toString(transform), transition };

  const priorityColors: Record<string, string> = {
    "low": "bg-green-500/20 text-green-400 border-green-500/30",
    "medium": "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
    "high": "bg-red-500/20 text-red-400 border-red-500/30"
  };

  let outlineStyles = "border-white/10 hover:border-white/20";
  if (task.status === "todo") outlineStyles = "border-[#00FFFF] shadow-[0_0_15px_rgba(0,255,255,0.15)]";
  else if (task.status === "progress") outlineStyles = "border-[#FFA500] shadow-[0_0_15px_rgba(255,165,0,0.15)]";
  else if (task.status === "done") outlineStyles = "border-[#22C55E] shadow-[0_0_15px_rgba(34,197,94,0.15)] opacity-80";

  return (
    <div
      ref={setNodeRef}
      style={style}
      {...attributes}
      {...listeners}
      onClick={onClick}
      className={`bg-black/80 backdrop-blur-sm border p-4 rounded-xl transition-all cursor-grab active:cursor-grabbing flex flex-col ${
        isDragging ? "opacity-50 border-violet-500 scale-105 z-50 relative" : `${outlineStyles}`
      }`}
    >
      <div className="flex justify-between items-start gap-2 mb-3">
        <h3 className={`text-sm font-bold leading-snug line-clamp-2 select-none ${task.status === "done" ? 'text-green-400 line-through' : 'text-white'}`}>
          {task.task_name}
        </h3>
        {task.status === "done" && <CheckCircle2 className="w-5 h-5 text-green-500 shrink-0" />}
      </div>

      <div className="flex items-center gap-2 mb-4">
        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${priorityColors[task.priority] || priorityColors.medium}`}>
          {task.priority.toUpperCase()}
        </span>
        {task.due_date && (
          <span className="text-[10px] font-medium text-red-300 flex items-center gap-1 bg-red-950/40 px-2 py-0.5 rounded-full">
            <CalendarDays className="w-3 h-3" />
            {new Date(task.due_date).toLocaleDateString()}
          </span>
        )}
      </div>
      
      {/* Progress Bar */}
      <div className="mt-auto mb-3">
         <div className="w-full bg-white/5 h-1.5 rounded-full overflow-hidden">
            <div 
              className={`h-full ${task.status === "done" ? "bg-green-500" : "bg-gradient-to-r from-cyan-400 to-orange-400"}`}
              style={{ width: `${task.status === "done" ? 100 : task.progress}%` }}
            />
         </div>
      </div>

      <div className="flex items-center justify-between pt-3 border-t border-white/5">
        <span className="text-[10px] text-gray-400 font-medium flex gap-1 items-center">
          <CheckSquare className="w-3 h-3" /> {task.subtasks?.length || 0} subtasks
        </span>
        <span className="text-[10px] text-gray-500">
          {new Date(task.created_at).toLocaleDateString()}
        </span>
      </div>
    </div>
  );
}

// --- Status Column Component ---
function KanbanColumn({ id, status, title, color, tasks, onTaskClick }: any) {
  const { setNodeRef, isOver } = useDroppable({
    id: id,
    data: { type: "Column", containerId: id }
  });

  return (
    <div 
      ref={setNodeRef}
      className={`glass rounded-2xl p-4 border-t-4 ${color} flex flex-col min-h-[600px] transition-all duration-300 ${isOver ? 'bg-white/5 border border-dashed border-white/30 scale-[1.01]' : 'border border-transparent'}`}
    >
      <div className="flex justify-between items-center mb-6 px-2">
        <h2 className="text-lg font-bold text-white/90">{title}</h2>
        <span className="bg-white/10 text-white/70 text-xs font-bold px-3 py-1 rounded-full">{tasks.length}</span>
      </div>

      <SortableContext items={tasks.map((t: any) => t.id.toString())} strategy={verticalListSortingStrategy}>
        <div className="flex-1 flex flex-col gap-4 min-h-[100px]">
          {tasks.length === 0 && (
            <div className={`h-full flex-1 flex items-center justify-center border-2 border-dashed rounded-xl min-h-[100px] transition-all ${isOver ? 'border-white/40 bg-white/5' : 'border-white/5'}`}>
              <p className={`text-sm ${isOver ? 'text-white font-bold' : 'text-gray-500'}`}>
                {isOver ? "Drop Here" : "No tasks in this column"}
              </p>
            </div>
          )}
          {tasks.map((task: any) => (
            <SortableCard key={task.id} task={task} onClick={() => onTaskClick(task)} />
          ))}
        </div>
      </SortableContext>
    </div>
  );
}

export default function KanbanPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [email, setEmail] = useState("");
  const [board, setBoard] = useState<Board>({ todo: [], progress: [], done: [] });
  const [search, setSearch] = useState("");
  const [filterPriority, setFilterPriority] = useState("all");
  const [toastStr, setToastStr] = useState("");
  const [activeTask, setActiveTask] = useState<Task | null>(null);

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 5 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates })
  );

  useEffect(() => { fetchUserAndBoard(); }, []);

  const fetchUserAndBoard = async () => {
    try {
      const userRes = await api.get("/users/me");
      setEmail(userRes.data.email);
      const boardRes = await api.get(`/kanban/${userRes.data.email}`);
      setBoard(boardRes.data);
      
      // Update currently active task if modal is open
      if (activeTask) {
        const boards = [boardRes.data.todo, boardRes.data.progress, boardRes.data.done];
        for (const list of boards) {
            const upTask = list.find((t: Task) => t.id === activeTask.id);
            if (upTask) setActiveTask(upTask);
        }
      }
    } catch (err: any) {
      if (err.response?.status === 401) router.push("/login");
    } finally {
      setLoading(false);
    }
  };

  const showToast = (msg: string) => {
    setToastStr(msg);
    setTimeout(() => setToastStr(""), 4000);
  };

  const onDragOver = (event: DragOverEvent) => {
    const { active, over } = event;
    if (!over) return;

    const activeId = active.id.toString();
    const overId = over.id.toString();
    const isOverAColumn = over.data.current?.type === "Column";

    let activeContainer, overContainer;
    for (const key of ["todo", "progress", "done"] as Array<keyof Board>) {
      if (board[key].some(t => t.id.toString() === activeId)) activeContainer = key;
      if (board[key].some(t => t.id.toString() === overId) || (isOverAColumn && overId === key)) overContainer = key;
    }

    if (!activeContainer || !overContainer || activeContainer === overContainer) return;

    // Optimistic UI move cross columns
    setBoard((prev) => {
      const activeItems = [...prev[activeContainer as keyof Board]];
      const overItems = [...prev[overContainer as keyof Board]];
      const activeIndex = activeItems.findIndex(t => t.id.toString() === activeId);
      
      const [item] = activeItems.splice(activeIndex, 1);
      item.status = overContainer; // mapping To Do -> "todo", etc is consistent.

      const overIndex = overItems.findIndex(t => t.id.toString() === overId);
      const newIndex = overIndex >= 0 ? overIndex : overItems.length;
      overItems.splice(newIndex, 0, item);

      return { ...prev, [activeContainer as keyof Board]: activeItems, [overContainer as keyof Board]: overItems };
    });
  };

  const onDragEnd = async (event: DragEndEvent) => {
    const { active, over } = event;
    if (!over) return;
    
    // Determine the container we dropped it into
    let overContainer = over.id.toString(); // if it's dropping over a column area
    if (over.data.current?.type === "Task") {
      // Find which column the target task belongs to
      for (const key of ["todo", "progress", "done"] as Array<keyof Board>) {
         if (board[key].some(t => t.id.toString() === over.id.toString())) {
             overContainer = key; break;
         }
      }
    }

    if (!["todo", "progress", "done"].includes(overContainer)) return;
    
    console.log("Dragging task:", active.id);
    console.log("Dropped in:", overContainer);

    try {
      await api.put("/kanban/update-status", {
        task_id: parseInt(active.id.toString()),
        status: overContainer
      });
      if (overContainer === "done") {
         showToast("Task Completed Successfully! 🎉");
      }
    } catch (err) {
      console.error("Failed to update status", err);
      fetchUserAndBoard(); // revert on fail
    }
  };

  if (loading) return <div className="flex-1 flex items-center justify-center min-h-[calc(100vh-64px)]"><Loader2 className="w-8 h-8 animate-spin text-violet-500" /></div>;

  const getFilteredTasks = (tasks: Task[]) => {
    return tasks.filter(t => 
      (t.task_name.toLowerCase().includes(search.toLowerCase()) || (t.notes || "").toLowerCase().includes(search.toLowerCase())) &&
      (filterPriority === "all" || t.priority === filterPriority)
    );
  };

  const completedCount = board.done.length;
  const totalTasks = [...board.todo, ...board.progress, ...board.done];
  const pendingCount = totalTasks.length - completedCount;
  const overallProgress = totalTasks.length ? Math.round((completedCount / totalTasks.length) * 100) : 0;

  return (
    <div className="container mx-auto px-4 py-8 relative">
      
      {/* Toast Overlay */}
      {toastStr && (
         <div className="fixed bottom-6 right-6 z-[100] bg-green-500/20 border border-green-500/50 text-green-400 px-6 py-3 rounded-xl shadow-[0_0_20px_rgba(34,197,94,0.3)] animate-in slide-in-from-bottom-5 font-bold flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5"/> {toastStr}
         </div>
      )}

      {/* Analytics Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-8 gap-6">
        <div>
          <h1 className="text-4xl font-black bg-clip-text text-transparent bg-gradient-to-r from-violet-400 to-cyan-400 uppercase tracking-tighter mb-2">
            Kanban Hub
          </h1>
          <p className="text-gray-400">Master your projects with interactive task tracking.</p>
        </div>

        <div className="flex gap-4">
          <div className="glass px-6 py-3 rounded-2xl border-white/5 text-center min-w[100px]">
            <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider mb-1">Completed</p>
            <p className="text-2xl font-bold text-green-400 leading-none">{completedCount}</p>
          </div>
          <div className="glass px-6 py-3 rounded-2xl border-white/5 text-center min-w[100px]">
            <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider mb-1">Pending</p>
            <p className="text-2xl font-bold text-orange-400 leading-none">{pendingCount}</p>
          </div>
          <div className="glass px-6 py-3 rounded-2xl border-white/5 text-center min-w[100px]">
            <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider mb-1">Progress</p>
            <p className="text-2xl font-bold text-cyan-400 leading-none">{overallProgress}%</p>
          </div>
        </div>
      </div>

      {/* Filter Toolbar */}
      <div className="flex flex-col sm:flex-row gap-4 mb-8">
        <div className="relative flex-1">
          <Search className="w-5 h-5 absolute left-4 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search projects by name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-black/40 border border-white/5 rounded-2xl pl-12 pr-4 py-3 outline-none focus:border-violet-500 transition-colors"
          />
        </div>
        <div className="relative">
          <Filter className="w-5 h-5 absolute left-4 top-1/2 -translate-y-1/2 text-gray-500" />
          <select
            value={filterPriority}
            onChange={(e) => setFilterPriority(e.target.value)}
            className="w-full sm:w-48 bg-black/40 border border-white/5 rounded-2xl pl-12 pr-4 py-3 outline-none focus:border-violet-500 appearance-none text-white"
          >
            <option value="all">All Priorities</option>
            <option value="high">🔴 High Priority</option>
            <option value="medium">🟠 Medium Priority</option>
            <option value="low">🟢 Low Priority</option>
          </select>
        </div>
      </div>

      {/* Drag & Drop Board */}
      <DndContext sensors={sensors} collisionDetection={closestCorners} onDragOver={onDragOver} onDragEnd={onDragEnd}>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
          <KanbanColumn
            id="todo"
            status="todo"
            title="To Do"
            color="border-cyan-500/50"
            tasks={getFilteredTasks(board.todo)}
            onTaskClick={setActiveTask}
          />
          <KanbanColumn
            id="progress"
            status="progress"
            title="In Progress"
            color="border-orange-500/50"
            tasks={getFilteredTasks(board.progress)}
            onTaskClick={setActiveTask}
          />
          <KanbanColumn
            id="done"
            status="done"
            title="Completed"
            color="border-green-500/50"
            tasks={getFilteredTasks(board.done)}
            onTaskClick={setActiveTask}
          />
        </div>
      </DndContext>

      {/* Task Insight Modal */}
      {activeTask && <TaskModal task={activeTask} onClose={() => setActiveTask(null)} onUpdate={fetchUserAndBoard} />}
    </div>
  );
}
