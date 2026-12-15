"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Database, Loader2 } from "lucide-react";

import { authClient } from "@/lib/auth/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ThemeToggle } from "@/components/layout/theme-toggle";

interface AuthFormProps {
  mode: "login" | "register";
}

export function AuthForm({ mode }: AuthFormProps) {
  const router = useRouter();
  const isRegister = mode === "register";

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const result = isRegister
        ? await authClient.signUp.email({
            name,
            email,
            password,
          })
        : await authClient.signIn.email({
            email,
            password,
          });

      if (result.error) {
        throw new Error(
          result.error.message ?? "Authentication failed."
        );
      }

      const { data: session } =
        await authClient.getSession();

      if (!session?.user) {
        if (isRegister) {
          router.replace("/login");
          return;
        }

        throw new Error("Unable to establish a session.");
      }

      router.replace("/ask");
      router.refresh();

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Authentication failed."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-dvh items-center justify-center bg-background px-6 py-12">

      <div className="absolute right-6 top-6">
        <ThemeToggle />
      </div>

      <div className="w-full max-w-sm space-y-8">

        <div className="space-y-4 text-center">

          <div className="mx-auto flex size-14 items-center justify-center rounded-xl bg-brand-royal text-white">
            <Database size={28} />
          </div>

          <h1 className="text-2xl font-semibold">
            Querix
          </h1>

          <h2 className="text-xl font-medium">
            {isRegister
              ? "Create your account"
              : "Welcome back"}
          </h2>

          <p className="text-sm text-muted-foreground">
            Explore your database using natural language.
          </p>

        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-5 rounded-xl border border-border bg-card p-6"
        >

          {isRegister && (
            <div className="space-y-2">
              <label
                htmlFor="name"
                className="text-sm font-medium"
              >
                Full name
              </label>

              <Input
                id="name"
                autoComplete="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </div>
          )}

          <div className="space-y-2">
            <label
              htmlFor="email"
              className="text-sm font-medium"
            >
              Email
            </label>

            <Input
              id="email"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="space-y-2">
            <label
              htmlFor="password"
              className="text-sm font-medium"
            >
              Password
            </label>

            <Input
              id="password"
              type="password"
              autoComplete={
                isRegister
                  ? "new-password"
                  : "current-password"
              }
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={8}
              required
            />
          </div>

          {error && (
            <p role="alert" className="text-sm text-destructive">
              {error}
            </p>
          )}

          <Button
            type="submit"
            className="w-full"
            disabled={loading}
          >
            {loading && (
              <Loader2 className="size-4 animate-spin" />
            )}

            {isRegister ? "Create account" : "Sign in"}
          </Button>

          <p className="text-center text-sm text-muted-foreground">
            {isRegister
              ? "Already have an account?"
              : "Don't have an account?"}

            {" "}

            <Link
              href={isRegister ? "/login" : "/register"}
              className="font-medium text-primary"
            >
              {isRegister ? "Sign in" : "Register"}
            </Link>
          </p>

        </form>

        <p className="text-center text-xs text-muted-foreground">
          Developed by{" "}
          <span className="font-medium text-primary">
            Tahmid
          </span>
        </p>

      </div>

    </main>
  );
}