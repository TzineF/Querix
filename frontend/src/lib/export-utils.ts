
import type { ExecutionResult } from "@/types/api";

import {
  getCellValue,
  formatValue,
} from "@/lib/chart-utils";

function escapeCSV(value: unknown): string {
  let text =
    value === null || value === undefined
      ? ""
      : formatValue(value);

  // Protect spreadsheet applications from formula injection.
  if (
    typeof value === "string" &&
    /^[\s]*[=+\-@]|^[\t\r\n]/.test(text)
  ) {
    text = "'" + text;
  }

  return `"${text.replace(/"/g, '""')}"`;
}

export function exportCSV(
  execution: ExecutionResult
) {
  const header = execution.columns
    .map(escapeCSV)
    .join(",");

  const rows = execution.rows.map((row) =>
    execution.columns
      .map((column, index) =>
        escapeCSV(
          getCellValue(row, column, index)
        )
      )
      .join(",")
  );

  const csv = [header, ...rows].join("\r\n");

  const blob = new Blob(
    ["\uFEFF", csv],
    { type: "text/csv;charset=utf-8;" }
  );

  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");

  link.href = url;
  link.download = "sqlagent-results.csv";

  document.body.appendChild(link);

  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
