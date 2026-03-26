"use client";

import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";

export function Navbar() {
  const router = useRouter();
  const pathname = usePathname();
  const [isLogged, setIsLogged] = useState(false);

  useEffect(() => {
    setIsLogged(!!localStorage.getItem("token"));
  }, [pathname]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    setIsLogged(false);
    router.push("/login");
  };

  return (
    <nav className="sticky top-0 z-50 w-full border-b border-white/10 bg-black/50 backdrop-blur-xl">
      <div className="container mx-auto flex h-16 items-center justify-between px-4">
        <Link href="/" className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-lg bg-gradient-to-tr from-violet-600 to-cyan-500 flex items-center justify-center">
            <span className="font-bold text-white leading-none">S</span>
          </div>
          <span className="text-xl font-bold bg-gradient-to-r from-white to-gray-400 bg-clip-text text-transparent">
            SmartSage AI
          </span>
        </Link>
        <div className="flex items-center gap-6">
          {!isLogged ? (
            <>
              <Link href="/login" className="text-sm font-medium text-gray-300 hover:text-white transition-colors">
                Login
              </Link>
              <Link
                href="/signup"
                className="text-sm font-medium bg-white text-black px-4 py-2 rounded-full hover:bg-gray-200 transition-colors"
              >
                Sign up
              </Link>
            </>
          ) : (
            <>
              <Link href="/generate" className={cn("text-sm font-medium transition-colors hover:text-cyan-400", pathname === "/generate" ? "text-cyan-400" : "text-gray-300")}>Generate Ideas</Link>
              <Link href="/history" className={cn("text-sm font-medium transition-colors hover:text-cyan-400", pathname === "/history" ? "text-cyan-400" : "text-gray-300")}>History</Link>
              <Link href="/saved" className={cn("text-sm font-medium transition-colors hover:text-cyan-400", pathname === "/saved" ? "text-cyan-400" : "text-gray-300")}>Saved</Link>
              <Link href="/kanban" className={cn("text-sm font-medium transition-colors hover:text-cyan-400", pathname === "/kanban" ? "text-cyan-400" : "text-gray-300")}>Kanban</Link>
              <Link href="/dashboard" className={cn("text-sm font-medium transition-colors hover:text-cyan-400", pathname === "/dashboard" ? "text-cyan-400" : "text-gray-300")}>Dashboard</Link>
              <Link href="/profile" className={cn("text-sm font-medium transition-colors hover:text-cyan-400", pathname === "/profile" ? "text-cyan-400" : "text-gray-300")}>Profile</Link>
              <button
                onClick={handleLogout}
                className="text-sm font-medium text-red-400 hover:text-red-300 transition-colors ml-4"
              >
                Logout
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
