"use client";

import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import MenuItem from "@mui/material/MenuItem";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { useState } from "react";

export type PreviewFormField = {
  name: string;
  label: string;
  required?: boolean;
  multiline?: boolean;
  options?: string[];
  defaultValue?: string;
};

type PreviewCreateFormProps = {
  title: string;
  description: string;
  fields: PreviewFormField[];
  submitLabel: string;
};

export function PreviewCreateForm({
  title,
  description,
  fields,
  submitLabel,
}: PreviewCreateFormProps) {
  const [submitted, setSubmitted] = useState(false);

  return (
    <Card>
      <CardContent sx={{ p: { xs: 3, sm: 4 } }}>
        <form
          onSubmit={(event) => {
            event.preventDefault();
            setSubmitted(true);
          }}
        >
          <Stack spacing={3}>
            <Box>
              <Typography variant="h6">{title}</Typography>
              <Typography color="text.secondary" sx={{ mt: 0.5 }}>
                {description}
              </Typography>
            </Box>

            {fields.map((field) =>
              field.options ? (
                <TextField
                  key={field.name}
                  select
                  name={field.name}
                  label={field.label}
                  required={field.required}
                  defaultValue={field.defaultValue ?? field.options[0]}
                  fullWidth
                >
                  {field.options.map((option) => (
                    <MenuItem key={option} value={option}>
                      {option}
                    </MenuItem>
                  ))}
                </TextField>
              ) : (
                <TextField
                  key={field.name}
                  name={field.name}
                  label={field.label}
                  required={field.required}
                  multiline={field.multiline}
                  minRows={field.multiline ? 4 : undefined}
                  defaultValue={field.defaultValue}
                  fullWidth
                />
              ),
            )}

            <Button type="submit" variant="contained">
              {submitLabel}
            </Button>

            {submitted ? (
              <Alert severity="info" role="status">
                Pratinjau saja — data tidak dikirim atau disimpan ke backend.
              </Alert>
            ) : null}
          </Stack>
        </form>
      </CardContent>
    </Card>
  );
}
