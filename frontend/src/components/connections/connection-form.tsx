"use client";

import { useState } from "react";
import { Loader2 } from "lucide-react";

import {
  useConnection,
  useDeleteConnection,
  useSaveConnection,
} from "@/hooks/use-monitoring";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";


const emptyForm = {
  host: "",
  port: "5432",
  database: "",
  username: "",
  password: "",
};

const fields = [
  { name: "host", label: "Host", type: "text", placeholder: "db.example.com" },
  { name: "port", label: "Port", type: "number", placeholder: "5432" },
  { name: "database", label: "Database name", type: "text", placeholder: "postgres" },
  { name: "username", label: "Username", type: "text", placeholder: "readonly_user" },
  { name: "password", label: "Password", type: "password", placeholder: "" },
] as const;


export function ConnectionForm({ userId }: { userId: string }) {

  const connection = useConnection(userId);
  const save = useSaveConnection(userId);
  const remove = useDeleteConnection(userId);

  const [form, setForm] = useState(emptyForm);

  const current = connection.data;
  const busy = save.isPending || remove.isPending;
  const error = save.error ?? remove.error ?? connection.error;

  function handleSubmit(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();
    remove.reset();

    save.mutate(
      { ...form, port: Number(form.port) },
      { onSuccess: () => setForm(emptyForm) }
    );
  }

  function handleRemove() {
    if (!window.confirm(
      "Remove your saved database credentials and use the demo database?"
    )) {
      return;
    }

    save.reset();
    remove.mutate();
  }

  return (
    <Card className="gap-5 p-6">

      <div>
        <h2 className="font-semibold">
          {current?.source === "user"
            ? "Replace your database"
            : "Connect your database"}
        </h2>

        <p className="mt-1 text-sm text-muted-foreground">
          {current?.source === "user"
            ? `Using ${current.database} on ${current.host}:${current.port} as ${current.username}.`
            : current?.source === "demo"
              ? "You are using the demo database."
              : "Loading current connection..."}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">

        <div className="grid gap-4 sm:grid-cols-2">
          {fields.map((field) => (
            <div key={field.name} className="space-y-2">
              <label
                htmlFor={`connection-${field.name}`}
                className="text-sm font-medium"
              >
                {field.label}
              </label>

              <Input
                id={`connection-${field.name}`}
                type={field.type}
                placeholder={field.placeholder}
                autoComplete={
                  field.type === "password" ? "new-password" : "off"
                }
                min={field.type === "number" ? 1 : undefined}
                max={field.type === "number" ? 65535 : undefined}
                value={form[field.name]}
                onChange={(event) =>
                  setForm({
                    ...form,
                    [field.name]: event.target.value,
                  })
                }
                required
              />
            </div>
          ))}
        </div>

        <p className="text-xs text-muted-foreground">
          Queries run read-only and your password is stored encrypted. For
          extra safety, use a database user that only has SELECT permission.
          Table and column names, your questions and recent answers are sent
          to the AI provider.
        </p>

        {error && (
          <p
            role="alert"
            className="rounded-lg bg-destructive/10 p-3 text-sm text-destructive"
          >
            {error.message}
          </p>
        )}

        <div className="flex flex-wrap gap-3">
          <Button type="submit" disabled={busy}>
            {save.isPending && (
              <Loader2 className="size-4 animate-spin" />
            )}
            Test and save
          </Button>

          {current?.source === "user" && (
            <Button
              type="button"
              variant="outline"
              disabled={busy}
              onClick={handleRemove}
            >
              Use demo database
            </Button>
          )}
        </div>

      </form>

    </Card>
  );
}
