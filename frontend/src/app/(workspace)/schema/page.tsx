
"use client";

import { useState } from "react";

import {
  Database,
  Table2,
  Eye,
  RefreshCw,
  Loader2,
  AlertCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import { useSchema } from "@/hooks/use-schema";

import {
  TableList,
  getTableKey,
} from "@/components/schema/table-list";

import {
  TableDetails,
} from "@/components/schema/table-details";

export default function SchemaPage() {
  const [selectedKey, setSelectedKey] =
    useState<string | null>(null);

  const {
    data,
    isPending,
    isFetching,
    isError,
    error,
    refetch,
  } = useSchema();

  const tables = data?.tables ?? [];

  const selectedTable =
    tables.find(
      (table) => getTableKey(table) === selectedKey
    ) ??
    tables[0] ??
    null;

  const tableCount = tables.filter(
    (table) => table.kind === "table"
  ).length;

  const viewCount = tables.filter(
    (table) => table.kind === "view"
  ).length;

  const columnCount = tables.reduce(
    (total, table) =>
      total + table.columns.length,
    0
  );

  const schemaCount = new Set(
    tables.map(
      (table) => table.schema_name ?? ""
    )
  ).size;

  const statistics = [
    {
      label: "Schemas",
      value: schemaCount,
      icon: Database,
    },
    {
      label: "Tables",
      value: tableCount,
      icon: Table2,
    },
    {
      label: "Views",
      value: viewCount,
      icon: Eye,
    },
    {
      label: "Total columns",
      value: columnCount,
      icon: Table2,
    },
  ];

  return (
    <div className="mx-auto w-full max-w-7xl space-y-6 p-6 md:p-8">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div className="space-y-2">

          <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">
            Schema explorer
          </h1>

          <p className="text-sm text-muted-foreground">
            Explore tables, columns and relationships
            in your connected database.
          </p>

        </div>

        <Button
          variant="outline"
          disabled={isFetching}
          onClick={() => refetch()}
        >
          <RefreshCw
            className={`mr-2 size-4 ${
              isFetching ? "animate-spin" : ""
            }`}
          />

          Refresh schema
        </Button>

      </div>

      {isPending ? (
        <div className="flex min-h-80 items-center justify-center gap-3 text-sm text-muted-foreground">

          <Loader2 className="size-5 animate-spin" />

          Discovering database schema...

        </div>
      ) : isError ? (
        <div className="space-y-4 rounded-xl border border-destructive/30 bg-destructive/5 p-6">

          <div className="flex items-center gap-2 text-destructive">
            <AlertCircle className="size-5" />

            <h2 className="font-medium">
              Unable to retrieve schema
            </h2>
          </div>

          <p className="text-sm text-muted-foreground">
            {error.message}
          </p>

          <Button
            variant="outline"
            onClick={() => refetch()}
          >
            Retry
          </Button>

        </div>
      ) : (
        <>

          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">

            {statistics.map((item) => (
              <div
                key={item.label}
                className="rounded-xl border border-border bg-card p-4"
              >

                <div className="flex items-center justify-between gap-2">

                  <p className="text-sm text-muted-foreground">
                    {item.label}
                  </p>

                  <item.icon className="size-4 text-primary" />

                </div>

                <p className="mt-3 text-2xl font-semibold">
                  {item.value}
                </p>

              </div>
            ))}

          </div>

          <div className="grid items-start gap-5 lg:grid-cols-[260px_minmax(0,1fr)]">

            <TableList
              tables={tables}
              selectedTable={
                selectedTable
                  ? getTableKey(selectedTable)
                  : null
              }
              onSelect={setSelectedKey}
            />

            {selectedTable ? (
              <TableDetails
                key={getTableKey(selectedTable)}
                table={selectedTable}
              />
            ) : (
              <div className="flex min-h-64 flex-col items-center justify-center gap-3 rounded-xl border border-border bg-card">

                <Database className="size-8 text-muted-foreground" />

                <p className="text-sm text-muted-foreground">
                  No database objects discovered.
                </p>

              </div>
            )}

          </div>

        </>
      )}

    </div>
  );
}
