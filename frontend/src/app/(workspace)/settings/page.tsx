
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import { useQueryClient } from "@tanstack/react-query";

import {
  User,
  BrainCircuit,
  Database,
  Sun,
  Moon,
  Monitor,
  LogOut,
} from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { useApplicationSettings } from "@/hooks/use-monitoring";

import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";


export default function SettingsPage() {

  const router = useRouter();
  const queryClient = useQueryClient();

  const { theme, setTheme } = useTheme();

  const { data: session, isPending } =
    authClient.useSession();

  const settings = useApplicationSettings(
    session?.user?.id ?? ""
  );

  const [signingOut, setSigningOut] = useState(false);
  const [logoutError, setLogoutError] = useState("");

  async function handleSignOut() {

    setSigningOut(true);
    setLogoutError("");

    try {

      const result = await authClient.signOut();

      if (result.error) {
        throw new Error("Unable to sign out.");
      }

      queryClient.clear();

      router.replace("/login");
      router.refresh();

    } catch {

      setLogoutError(
        "Unable to sign out. Please try again."
      );

    } finally {

      setSigningOut(false);
    }
  }

  if (isPending) {
    return <p className="p-6">Loading session...</p>;
  }

  if (!session?.user?.id) {
    return <p className="p-6">Please sign in.</p>;
  }

  const data = settings.data;

  const providerSettings = [
    {
      label: "Provider",
      value: data?.provider ?? "—",
    },
    {
      label: "Model",
      value: data?.model ?? "—",
    },
    {
      label: "Temperature",
      value: data?.temperature ?? "—",
    },
    {
      label: "Request timeout",
      value: data
        ? `${data.llm_timeout} seconds`
        : "—",
    },
  ];

  const databaseSettings = [
    {
      label: "Statement timeout",
      value: data
        ? `${data.database_timeout} seconds`
        : "—",
    },
    {
      label: "Maximum result rows",
      value: data?.max_rows ?? "—",
    },
  ];

  const themes = [
    { value: "light", label: "Light", icon: Sun },
    { value: "dark", label: "Dark", icon: Moon },
    { value: "system", label: "System", icon: Monitor },
  ];

  return (
    <div className="mx-auto max-w-4xl space-y-6 p-6">

      <div>
        <h1 className="text-2xl font-semibold">
          Settings
        </h1>

        <p className="mt-1 text-sm text-muted-foreground">
          Manage your preferences and view application configuration.
        </p>
      </div>

      <Card className="gap-4 p-6">

        <div className="flex items-center gap-2">
          <User className="size-5 text-primary" />
          <h2 className="font-semibold">Account</h2>
        </div>

        <div className="space-y-1">

          <p className="font-medium">
            {session.user.name || "SQLAgent user"}
          </p>

          <p className="text-sm text-muted-foreground">
            {session.user.email}
          </p>

        </div>

        <p className="text-xs text-muted-foreground">
          Authentication managed by Neon Auth.
        </p>

      </Card>

      <Card className="gap-4 p-6">

        <h2 className="font-semibold">
          Appearance
        </h2>

        <div className="grid grid-cols-3 gap-3">

          {themes.map((item) => (
            <Button
              key={item.value}
              variant={
                theme === item.value
                  ? "default"
                  : "outline"
              }
              className="h-20 flex-col gap-2"
              onClick={() => setTheme(item.value)}
            >
              <item.icon className="size-5" />
              {item.label}
            </Button>
          ))}

        </div>

      </Card>

      {settings.isError && (
        <Card className="gap-3 p-5">

          <p className="text-sm text-destructive">
            {settings.error.message}
          </p>

          <Button
            variant="outline"
            onClick={() => settings.refetch()}
          >
            Retry
          </Button>

        </Card>
      )}

      <Card className="gap-4 p-6">

        <div className="flex items-center gap-2">
          <BrainCircuit className="size-5 text-primary" />

          <h2 className="font-semibold">
            LLM configuration
          </h2>
        </div>

        <div className="divide-y divide-border">

          {providerSettings.map((item) => (
            <div
              key={item.label}
              className="flex items-center justify-between gap-4 py-3"
            >
              <span className="text-sm text-muted-foreground">
                {item.label}
              </span>

              <span className="break-all text-right text-sm font-medium">
                {item.value}
              </span>
            </div>
          ))}

        </div>

        <p className="text-xs text-muted-foreground">
          Provider settings are managed by the backend environment.
        </p>

      </Card>

      <Card className="gap-4 p-6">

        <div className="flex items-center gap-2">
          <Database className="size-5 text-primary" />

          <h2 className="font-semibold">
            Database configuration
          </h2>
        </div>

        <div className="divide-y divide-border">

          {databaseSettings.map((item) => (
            <div
              key={item.label}
              className="flex items-center justify-between gap-4 py-3"
            >
              <span className="text-sm text-muted-foreground">
                {item.label}
              </span>

              <span className="text-sm font-medium">
                {item.value}
              </span>
            </div>
          ))}

        </div>

      </Card>

      <Card className="gap-4 p-6">

        <h2 className="font-semibold">
          Session
        </h2>

        {logoutError && (
          <p className="text-sm text-destructive">
            {logoutError}
          </p>
        )}

        <Button
          variant="destructive"
          className="w-fit"
          onClick={handleSignOut}
          disabled={signingOut}
        >
          <LogOut className="mr-2 size-4" />

          {signingOut ? "Signing out..." : "Sign out"}
        </Button>

      </Card>

    </div>
  );
}
