"use client";

import SearchRoundedIcon from "@mui/icons-material/SearchRounded";
import Box from "@mui/material/Box";
import InputAdornment from "@mui/material/InputAdornment";
import Table from "@mui/material/Table";
import TableBody from "@mui/material/TableBody";
import TableCell from "@mui/material/TableCell";
import TableContainer from "@mui/material/TableContainer";
import TableHead from "@mui/material/TableHead";
import TableRow from "@mui/material/TableRow";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import NextLink from "next/link";
import { useMemo, useState } from "react";

import { StatePanel } from "@/components/ui/StatePanel";

export type PreviewTableColumn = {
  key: string;
  label: string;
  hideOnMobile?: boolean;
};

type PreviewTableProps = {
  rows: ReadonlyArray<Record<string, string | number | boolean | null>>;
  columns: PreviewTableColumn[];
  baseHref?: string;
  searchPlaceholder?: string;
  emptyTitle?: string;
};

export function PreviewTable({
  rows,
  columns,
  baseHref,
  searchPlaceholder = "Cari data preview",
  emptyTitle = "Tidak ada data preview",
}: PreviewTableProps) {
  const [query, setQuery] = useState("");
  const filteredRows = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) {
      return rows;
    }

    return rows.filter((row) =>
      columns.some((column) =>
        String(row[column.key] ?? "")
          .toLowerCase()
          .includes(normalized),
      ),
    );
  }, [columns, query, rows]);

  return (
    <Box>
      <TextField
        fullWidth
        size="small"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder={searchPlaceholder}
        aria-label={searchPlaceholder}
        slotProps={{
          input: {
            startAdornment: (
              <InputAdornment position="start">
                <SearchRoundedIcon fontSize="small" />
              </InputAdornment>
            ),
          },
        }}
        sx={{ mb: 2 }}
      />

      {filteredRows.length === 0 ? (
        <StatePanel
          variant="empty"
          title={emptyTitle}
          description="Coba kata kunci lain atau kembali ke daftar lengkap."
          minHeight={240}
        />
      ) : (
        <TableContainer
          sx={{
            border: 1,
            borderColor: "divider",
            borderRadius: 2,
            overflowX: "auto",
          }}
        >
          <Table aria-label="Daftar preview">
            <TableHead>
              <TableRow>
                {columns.map((column) => (
                  <TableCell
                    key={column.key}
                    sx={{
                      display: column.hideOnMobile
                        ? { xs: "none", md: "table-cell" }
                        : undefined,
                      fontWeight: 700,
                      whiteSpace: "nowrap",
                    }}
                  >
                    {column.label}
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredRows.map((row) => {
                const href = baseHref
                  ? `${baseHref}/${String(row.id)}`
                  : undefined;
                return (
                  <TableRow
                    key={String(row.id)}
                    hover
                    sx={{
                      cursor: href ? "pointer" : undefined,
                      "&:last-child td": { borderBottom: 0 },
                    }}
                  >
                    {columns.map((column) => (
                      <TableCell
                        key={column.key}
                        sx={{
                          display: column.hideOnMobile
                            ? { xs: "none", md: "table-cell" }
                            : undefined,
                          minWidth:
                            column.key === "title"
                              ? { xs: 160, md: 220 }
                              : undefined,
                        }}
                      >
                        <Typography
                          variant="body2"
                          component={
                            href && column.key === "title"
                              ? NextLink
                              : "span"
                          }
                          href={
                            href && column.key === "title" ? href : undefined
                          }
                          sx={{
                            fontWeight: column.key === "title" ? 600 : 400,
                            overflowWrap: "anywhere",
                            wordBreak: "break-word",
                            whiteSpace: "normal",
                          }}
                        >
                          {String(row[column.key] ?? "—")}
                        </Typography>
                      </TableCell>
                    ))}
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Box>
  );
}
