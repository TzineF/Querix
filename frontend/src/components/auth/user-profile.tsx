"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useQueryClient } from "@tanstack/react-query";
import { LogOut } from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { Button } from "@/components/ui/button";

export function UserProfile() {
  const router = useRouter();
  const queryClient = useQueryClient();

  const { data: session } = authClient.useSession();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogout() {
    setLoading(true);
    setError("");

    try {
      const result = await authClient.signOut();

      if (result.error) {
        throw new Error("Unable to sign out.");
      }

      queryClient.clear();

      router.replace("/login");
      router.refresh();

    } catch {
      setError("Unable to sign out. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  const user = session?.user;

  return (
    <div className="space-y-2">

      <div className="flex items-center gap-3">

        <div className="flex size-9 shrink-0 items-center justify-center rounded-full bg-brand-purple text-white">
          {(user?.name || user?.email || "U")
            .charAt(0)
            .toUpperCase()}
        </div>

        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium">
            {user?.name ?? "My workspace"}
          </p>

          <p className="truncate text-xs text-muted-foreground">
            {user?.email ?? "Loading profile..."}
          </p>
        </div>

        <Button
          variant="ghost"
          size="icon"
          disabled={loading}
          onClick={handleLogout}
          aria-label="Sign out"
        >
          <LogOut size={17} />
        </Button>

      </div>

      {error && (
        <p role="alert" className="text-xs text-destructive">
          {error}
        </p>
      )}

    </div>
  );
}