
import type { ExecutionResult } from "@/types/api";

export function getCellValue(
  row: unknown,
  column: string,
  index: number
): unknown {
  if (Array.isArray(row)) {
    return row[index];
  }

  if (row !== null && typeof row === "object") {
    return (row as Record<string, unknown>)[column];
  }

  return undefined;
}

export function formatValue(value: unknown): string {
  if (value === null || value === undefined) {
    return "NULL";
  }

  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  return String(value);
}

export function toNumber(value: unknown): number | null {
  if (typeof value === "number") {
    return Number.isFinite(value) ? value : null;
  }

  if (
    typeof value === "string" &&
    /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(
      value.trim()
    )
  ) {
    const number = Number(value);

    return Number.isFinite(number) ? number : null;
  }

  return null;
}

export function getNumericColumns(
  execution: ExecutionResult
): string[] {
  return execution.columns.filter((column, index) => {
    const values = execution.rows
      .map((row) => getCellValue(row, column, index))
      .filter((value) => value !== null && value !== undefined);

    return (
      values.length > 0 &&
      values.every((value) => toNumber(value) !== null)
    );
  });
}

export function buildChartData(
  execution: ExecutionResult,
  xColumn: string,
  yColumn: string
) {
  const xIndex = execution.columns.indexOf(xColumn);
  const yIndex = execution.columns.indexOf(yColumn);

  if (xIndex < 0 || yIndex < 0) return [];

  return execution.rows.map((row) => ({
    label: formatValue(
      getCellValue(row, xColumn, xIndex)
    ),

    value: toNumber(
      getCellValue(row, yColumn, yIndex)
    ),
  }));
}
