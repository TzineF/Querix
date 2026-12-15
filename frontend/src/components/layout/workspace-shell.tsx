"use client";

import { Sidebar } from "@/components/layout/sidebar";
import { Header } from "@/components/layout/header";

interface WorkspaceShellProps {
  children: React.ReactNode;
}

export function WorkspaceShell({
  children,
}: WorkspaceShellProps) {
  return (
    <div className="flex h-dvh overflow-hidden bg-background">

      <div className="hidden md:block">
        <Sidebar />
      </div>

      <div className="flex min-w-0 flex-1 flex-col">

        <Header />

        <main className="min-h-0 flex-1 overflow-y-auto">
          {children}
        </main>

      </div>

    </div>
  );
}
