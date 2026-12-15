
"use client";

import { useState } from "react";

import {
  Copy,
  Check,
  AlertCircle,
  Download,
  Table2,
  ChartNoAxesColumn,
} from "lucide-react";

import type { QueryResponse } from "@/types/api";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

import {
  Table,
  TableHeader,
  TableHead,
  TableBody,
  TableRow,
  TableCell,
} from "@/components/ui/table";

import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@/components/ui/tabs";

import {
  formatValue,
  getCellValue,
  getNumericColumns,
} from "@/lib/chart-utils";

import { exportCSV } from "@/lib/export-utils";

import {
  ResultChart,
} from "@/components/results/result-chart";

export function QueryResult({
  result,
}: {
  result: QueryResponse;
}) {
  const [copied, setCopied] = useState(false);

  const execution = result.execution;

  const canChart =
    execution !== null &&
    execution.rows.length > 0 &&
    execution.columns.length >= 2 &&
    getNumericColumns(execution).length > 0;

  async function copySQL() {
    if (!result.sql) return;

    try {
      await navigator.clipboard.writeText(
        result.sql
      );

      setCopied(true);

      setTimeout(
        () => setCopied(false),
        1500
      );
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="min-w-0 space-y-4">

      {result.status === "failed" && (
        <div className="flex items-start gap-2 rounded-lg border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">

          <AlertCircle className="size-5 shrink-0" />

          {result.error ?? "Query execution failed."}

        </div>
      )}

      {result.explanation && (
        <p className="text-sm leading-relaxed">
          {result.explanation}
        </p>
      )}

      {result.sql && (
        <Card className="gap-3 p-4">

          <div className="flex items-center justify-between">

            <p className="text-sm font-medium">
              Generated SQL
            </p>

            <Button
              variant="ghost"
              size="icon"
              onClick={copySQL}
              aria-label="Copy SQL"
            >
              {copied ? (
                <Check size={16} />
              ) : (
                <Copy size={16} />
              )}
            </Button>

          </div>

          <pre className="overflow-x-auto rounded-lg bg-background p-4 font-mono text-sm text-primary">
            {result.sql}
          </pre>

        </Card>
      )}

      {execution && (
        <Card className="min-w-0 gap-4 p-4">

          <div className="flex flex-wrap items-center justify-between gap-3">

            <div className="flex items-center gap-3">

              <p className="text-sm font-medium">
                Query results
              </p>

              <span className="text-xs text-success">
                {execution.row_count} rows
              </span>

            </div>

            <Button
              variant="outline"
              size="sm"
              disabled={execution.rows.length === 0}
              onClick={() => exportCSV(execution)}
            >
              <Download className="mr-1 size-4" />
              Export CSV
            </Button>

          </div>

          <Tabs defaultValue="table">

            <TabsList>

              <TabsTrigger value="table">
                <Table2 className="mr-1 size-4" />
                Table
              </TabsTrigger>

              <TabsTrigger
                value="chart"
                disabled={!canChart}
              >
                <ChartNoAxesColumn className="mr-1 size-4" />
                Chart
              </TabsTrigger>

            </TabsList>

            <TabsContent
              value="table"
              className="mt-4"
            >

              <div className="overflow-x-auto rounded-lg border border-border">

                <Table>

                  <TableHeader>
                    <TableRow>

                      {execution.columns.map(
                        (column, index) => (
                          <TableHead key={index}>
                            {column}
                          </TableHead>
                        )
                      )}

                    </TableRow>
                  </TableHeader>

                  <TableBody>

                    {execution.rows.map(
                      (row, rowIndex) => (
                        <TableRow key={rowIndex}>

                          {execution.columns.map(
                            (column, columnIndex) => (
                              <TableCell
                                key={columnIndex}
                              >
                                {formatValue(
                                  getCellValue(
                                    row,
                                    column,
                                    columnIndex
                                  )
                                )}
                              </TableCell>
                            )
                          )}

                        </TableRow>
                      )
                    )}

                    {execution.rows.length === 0 && (
                      <TableRow>
                        <TableCell
                          colSpan={Math.max(
                            execution.columns.length,
                            1
                          )}
                          className="py-6 text-center text-muted-foreground"
                        >
                          No records found.
                        </TableCell>
                      </TableRow>
                    )}

                  </TableBody>

                </Table>

              </div>

            </TabsContent>

            <TabsContent
              value="chart"
              className="mt-4"
            >
              {canChart && (
                <ResultChart
                  execution={execution}
                />
              )}
            </TabsContent>

          </Tabs>

          <p className="text-xs text-muted-foreground">
            Execution time:{" "}
            {execution.execution_ms.toFixed(2)} ms
          </p>

        </Card>
      )}

      <div className="flex flex-wrap gap-3 text-xs text-muted-foreground">

        {result.provider && (
          <span>
            Provider: {result.provider}
          </span>
        )}

        {result.model && (
          <span>
            Model: {result.model}
          </span>
        )}

        <span>
          Retries: {result.retry_count}
        </span>

      </div>

    </div>
  );
}