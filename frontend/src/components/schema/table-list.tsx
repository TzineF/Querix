
"use client";

import { useState } from "react";

import {
  Search,
  Table2,
  Eye,
} from "lucide-react";

import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import type { SchemaTable } from "@/types/api";

export function getTableKey(table: SchemaTable) {
  return table.schema_name
    ? `${table.schema_name}.${table.name}`
    : table.name;
}

interface TableListProps {
  tables: SchemaTable[];
  selectedTable: string | null;
  onSelect: (tableKey: string) => void;
}

export function TableList({
  tables,
  selectedTable,
  onSelect,
}: TableListProps) {
  const [search, setSearch] = useState("");

  const filteredTables = tables.filter((table) =>
    getTableKey(table)
      .toLowerCase()
      .includes(search.trim().toLowerCase())
  );

  return (
    <div className="flex min-w-0 flex-col rounded-xl border border-border bg-card">

      <div className="space-y-4 border-b border-border p-4">

        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold">
            Database objects
          </h2>

          <span className="text-xs text-muted-foreground">
            {tables.length}
          </span>
        </div>

        <div className="relative">
          <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />

          <Input
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
            placeholder="Search tables..."
            aria-label="Search database objects"
            className="pl-9"
          />
        </div>

      </div>

      <div className="max-h-[600px] space-y-1 overflow-y-auto p-2">

        {filteredTables.length === 0 && (
          <p className="p-4 text-sm text-muted-foreground">
            No matching database objects.
          </p>
        )}

        {filteredTables.map((table) => {
          const key = getTableKey(table);
          const active = selectedTable === key;

          const Icon =
            table.kind === "view" ? Eye : Table2;

          return (
            <button
              key={key}
              type="button"
              onClick={() => onSelect(key)}
              aria-pressed={active}
              className={cn(
                "flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left transition-colors",
                active
                  ? "bg-accent text-foreground"
                  : "hover:bg-accent/60"
              )}
            >
              <Icon className="size-4 shrink-0 text-primary" />

              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium">
                  {table.name}
                </p>

                <p className="truncate text-xs text-muted-foreground">
                  {table.schema_name ?? "Default schema"}
                  {" · "}
                  {table.kind}
                </p>
              </div>

              <span className="text-xs text-muted-foreground">
                {table.columns.length}
              </span>

            </button>
          );
        })}

      </div>
    </div>
  );
}
