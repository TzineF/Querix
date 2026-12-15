import { Suspense } from "react";
import { redirect } from "next/navigation";
import { connection } from "next/server";

import { auth } from "@/lib/auth/server";
import { WorkspaceShell } from "@/components/layout/workspace-shell";


async function ProtectedWorkspace({
  children,
}: {
  children: React.ReactNode;
}) {

  await connection();

  const { data: session } = await auth.getSession();

  if (!session?.user) {
    redirect("/login");
  }

  return (
    <WorkspaceShell>
      {children}
    </WorkspaceShell>
  );
}


export default function WorkspaceLayout({
  children,
}: {
  children: React.ReactNode;
}) {

  return (
    <Suspense
      fallback={
        <div className="flex min-h-screen items-center justify-center">
          Loading workspace...
        </div>
      }
    >
      <ProtectedWorkspace>
        {children}
      </ProtectedWorkspace>
    </Suspense>
  );
}