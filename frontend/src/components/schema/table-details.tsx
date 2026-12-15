
"use client";

import {
  KeyRound,
  Link2,
  Table2,
  Eye,
  Layers,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@/components/ui/tabs";

import type { SchemaTable } from "@/types/api";

import { getTableKey } from "./table-list";

interface TableDetailsProps {
  table: SchemaTable;
}

export function TableDetails({
  table,
}: TableDetailsProps) {
  const foreignKeyColumns = new Set(
    table.foreign_keys.flatMap(
      (foreignKey) => foreignKey.columns
    )
  );

  const primaryKeyCount = table.columns.filter(
    (column) => column.primary_key
  ).length;

  const Icon =
    table.kind === "view" ? Eye : Table2;

  return (
    <div className="min-w-0 space-y-6 rounded-xl border border-border bg-card p-5">

      <div className="flex flex-wrap items-center gap-4">

        <div className="rounded-xl bg-accent p-3">
          <Icon className="size-6 text-primary" />
        </div>

        <div className="min-w-0 flex-1">

          <div className="flex flex-wrap items-center gap-2">
            <h2 className="break-all text-xl font-semibold">
              {table.name}
            </h2>

            <Badge variant="secondary">
              {table.kind}
            </Badge>
          </div>

          <p className="mt-1 break-all text-sm text-muted-foreground">
            {getTableKey(table)}
          </p>

        </div>

      </div>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

        {[
          {
            label: "Columns",
            value: table.columns.length,
          },
          {
            label: "Rows",
            value: table.row_count ?? "Unknown",
          },
          {
            label: "Primary key columns",
            value: primaryKeyCount,
          },
          {
            label: "Indexes",
            value: table.indexes.length,
          },
        ].map((item) => (
          <div
            key={item.label}
            className="rounded-lg border border-border bg-background p-3"
          >
            <p className="text-xs text-muted-foreground">
              {item.label}
            </p>

            <p className="mt-2 text-lg font-semibold">
              {item.value}
            </p>
          </div>
        ))}

      </div>

      <Tabs defaultValue="columns">

        <TabsList className="flex h-auto flex-wrap">

          <TabsTrigger value="columns">
            Columns ({table.columns.length})
          </TabsTrigger>

          <TabsTrigger value="relationships">
            Relationships ({table.foreign_keys.length})
          </TabsTrigger>

          <TabsTrigger value="indexes">
            Indexes ({table.indexes.length})
          </TabsTrigger>

        </TabsList>

        <TabsContent value="columns" className="mt-4">

          <div className="overflow-x-auto rounded-lg border border-border">

            <Table>

              <TableHeader>
                <TableRow>
                  <TableHead>Column</TableHead>
                  <TableHead>Data type</TableHead>
                  <TableHead>Nullable</TableHead>
                  <TableHead>Keys</TableHead>
                </TableRow>
              </TableHeader>

              <TableBody>

                {table.columns.map((column) => (
                  <TableRow key={column.name}>

                    <TableCell className="font-medium">
                      {column.name}
                    </TableCell>

                    <TableCell className="font-mono text-xs text-primary">
                      {column.type}
                    </TableCell>

                    <TableCell>
                      {column.nullable ? "Yes" : "No"}
                    </TableCell>

                    <TableCell>
                      <div className="flex flex-wrap gap-2">

                        {column.primary_key && (
                          <Badge variant="outline">
                            <KeyRound className="mr-1 size-3" />
                            PK
                          </Badge>
                        )}

                        {foreignKeyColumns.has(
                          column.name
                        ) && (
                          <Badge variant="outline">
                            <Link2 className="mr-1 size-3" />
                            FK
                          </Badge>
                        )}

                      </div>
                    </TableCell>

                  </TableRow>
                ))}

                {table.columns.length === 0 && (
                  <TableRow>
                    <TableCell
                      colSpan={4}
                      className="py-6 text-center text-muted-foreground"
                    >
                      No column metadata available.
                    </TableCell>
                  </TableRow>
                )}

              </TableBody>

            </Table>

          </div>

        </TabsContent>

        <TabsContent
          value="relationships"
          className="mt-4 space-y-3"
        >

          {table.foreign_keys.length === 0 ? (
            <p className="rounded-lg border border-border p-5 text-sm text-muted-foreground">
              No foreign key relationships found.
            </p>
          ) : (
            table.foreign_keys.map(
              (foreignKey, index) => (
                <div
                  key={index}
                  className="space-y-3 rounded-lg border border-border p-4"
                >

                  <div className="flex items-center gap-2">
                    <Link2 className="size-4 text-primary" />

                    <span className="text-sm font-medium">
                      Foreign key {index + 1}
                    </span>
                  </div>

                  <div className="space-y-2 font-mono text-xs">

                    <p className="break-all">
                      {getTableKey(table)}
                      ({foreignKey.columns.join(", ")})
                    </p>

                    <p className="text-muted-foreground">
                      References
                    </p>

                    <p className="break-all text-primary">
                      {foreignKey.ref_table}
                      ({foreignKey.ref_columns.join(", ")})
                    </p>

                  </div>

                </div>
              )
            )
          )}

        </TabsContent>

        <TabsContent
          value="indexes"
          className="mt-4 space-y-3"
        >

          {table.indexes.length === 0 ? (
            <p className="rounded-lg border border-border p-5 text-sm text-muted-foreground">
              No indexes found.
            </p>
          ) : (
            table.indexes.map((index) => (
              <div
                key={index.name}
                className="space-y-3 rounded-lg border border-border p-4"
              >

                <div className="flex flex-wrap items-center gap-2">

                  <Layers className="size-4 text-primary" />

                  <span className="break-all text-sm font-medium">
                    {index.name}
                  </span>

                  {index.unique && (
                    <Badge variant="secondary">
                      Unique
                    </Badge>
                  )}

                </div>

                <p className="break-all font-mono text-xs text-muted-foreground">
                  {index.columns.join(", ")}
                </p>

              </div>
            ))
          )}

        </TabsContent>

      </Tabs>

    </div>
  );
}
