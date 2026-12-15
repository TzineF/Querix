
"use client";

import { useState } from "react";

import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

import { Button } from "@/components/ui/button";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import {
  getNumericColumns,
  buildChartData,
} from "@/lib/chart-utils";

import type { ExecutionResult } from "@/types/api";

type ChartType = "bar" | "line" | "pie";

const COLORS = [
  "var(--chart-1)",
  "var(--chart-2)",
  "var(--chart-3)",
  "var(--chart-4)",
  "var(--chart-5)",
];

export function ResultChart({
  execution,
}: {
  execution: ExecutionResult;
}) {
  const numericColumns =
    getNumericColumns(execution);

  const categoryColumns =
    execution.columns.filter(
      (column) => !numericColumns.includes(column)
    );

  const [chartType, setChartType] =
    useState<ChartType>("bar");

  const [selectedX, setSelectedX] = useState(
    categoryColumns[0] ??
      execution.columns[0] ??
      ""
  );

  const [selectedY, setSelectedY] = useState(
    numericColumns.find(
      (column) => column !== selectedX
    ) ?? ""
  );

  const xColumn = execution.columns.includes(selectedX)
    ? selectedX
    : execution.columns[0] ?? "";

  const yOptions = numericColumns.filter(
    (column) => column !== xColumn
  );

  const yColumn = yOptions.includes(selectedY)
    ? selectedY
    : yOptions[0] ?? "";

  const data = buildChartData(
    execution,
    xColumn,
    yColumn
  );

  const validValues = data.filter(
    (item) => item.value !== null
  );

  const pieAllowed =
    data.length > 0 &&
    data.every(
      (item) =>
        item.value !== null &&
        item.value >= 0
    ) &&
    data.some(
      (item) => (item.value ?? 0) > 0
    ) &&
    new Set(data.map((item) => item.label)).size ===
      data.length;

  const activeChart =
    chartType === "pie" && !pieAllowed
      ? "bar"
      : chartType;

  if (
    execution.rows.length === 0 ||
    execution.columns.length < 2 ||
    numericColumns.length === 0
  ) {
    return (
      <div className="rounded-lg border border-border p-8 text-center text-sm text-muted-foreground">
        This result does not contain enough
        numeric and categorical data for a chart.
      </div>
    );
  }

  const tooltipStyle = {
    backgroundColor: "var(--popover)",
    borderColor: "var(--border)",
    borderRadius: "8px",
    color: "var(--foreground)",
    fontSize: "12px",
  };

  const axisStyle = {
    fill: "var(--muted-foreground)",
    fontSize: 11,
  };

  return (
    <div className="min-w-0 space-y-5">

      <div className="flex flex-wrap gap-2">

        {(["bar", "line", "pie"] as const).map(
          (type) => (
            <Button
              key={type}
              size="sm"
              variant={
                activeChart === type
                  ? "default"
                  : "outline"
              }
              disabled={
                type === "pie" && !pieAllowed
              }
              onClick={() => setChartType(type)}
            >
              {type.charAt(0).toUpperCase() +
                type.slice(1)}
            </Button>
          )
        )}

      </div>

      <div className="grid gap-4 sm:grid-cols-2">

        <div className="space-y-2">

          <label className="text-xs text-muted-foreground">
            X-axis / Category
          </label>

          <Select
            value={xColumn}
            onValueChange={setSelectedX}
          >
            <SelectTrigger
              className="w-full"
              aria-label="Category column"
            >
              <SelectValue />
            </SelectTrigger>

            <SelectContent>
              {execution.columns.map((column) => (
                <SelectItem
                  key={column}
                  value={column}
                >
                  {column}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

        </div>

        <div className="space-y-2">

          <label className="text-xs text-muted-foreground">
            Y-axis / Value
          </label>

          <Select
            value={yColumn}
            onValueChange={setSelectedY}
          >
            <SelectTrigger
              className="w-full"
              aria-label="Numeric column"
            >
              <SelectValue placeholder="Select a value" />
            </SelectTrigger>

            <SelectContent>
              {yOptions.map((column) => (
                <SelectItem
                  key={column}
                  value={column}
                >
                  {column}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

        </div>

      </div>

      {!yColumn || validValues.length === 0 ? (
        <p className="p-6 text-center text-sm text-muted-foreground">
          Select a different category and numeric column.
        </p>
      ) : (
        <div className="h-[320px] w-full min-w-0">

          <ResponsiveContainer
            width="100%"
            height="100%"
          >

            {activeChart === "bar" ? (
              <BarChart
                data={data}
                margin={{
                  top: 10,
                  right: 10,
                  left: 0,
                  bottom: 10,
                }}
              >
                <CartesianGrid
                  stroke="var(--border)"
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis
                  dataKey="label"
                  tick={axisStyle}
                  minTickGap={15}
                />

                <YAxis tick={axisStyle} />

                <Tooltip
                  contentStyle={tooltipStyle}
                  labelStyle={{
                    color: "var(--foreground)",
                  }}
                  cursor={{
                    fill: "var(--muted)",
                  }}
                />

                <Bar
                  dataKey="value"
                  name={yColumn}
                  fill={COLORS[0]}
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>

            ) : activeChart === "line" ? (
              <LineChart
                data={data}
                margin={{
                  top: 10,
                  right: 10,
                  left: 0,
                  bottom: 10,
                }}
              >
                <CartesianGrid
                  stroke="var(--border)"
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis
                  dataKey="label"
                  tick={axisStyle}
                  minTickGap={15}
                />

                <YAxis tick={axisStyle} />

                <Tooltip
                  contentStyle={tooltipStyle}
                />

                <Line
                  type="linear"
                  dataKey="value"
                  name={yColumn}
                  stroke={COLORS[0]}
                  strokeWidth={2}
                  dot={data.length <= 30}
                  connectNulls={false}
                />
              </LineChart>

            ) : (
              <PieChart>
                <Pie
                  data={validValues}
                  dataKey="value"
                  nameKey="label"
                  innerRadius="40%"
                  outerRadius="70%"
                  paddingAngle={2}
                >
                  {validValues.map((_, index) => (
                    <Cell
                      key={index}
                      fill={
                        COLORS[index % COLORS.length]
                      }
                    />
                  ))}
                </Pie>

                <Tooltip
                  contentStyle={tooltipStyle}
                />

                <Legend />
              </PieChart>
            )}

          </ResponsiveContainer>

        </div>
      )}

      <p className="text-xs text-muted-foreground">
        {activeChart === "line"
          ? "Points follow the order returned by SQL."
          : activeChart === "pie"
            ? "Use pie charts only for parts of a meaningful total."
            : `${yColumn || "Value"} grouped by ${xColumn}`}
      </p>

    </div>
  );
}