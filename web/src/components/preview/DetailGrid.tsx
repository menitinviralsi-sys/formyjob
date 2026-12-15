import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

export type DetailGridItem = {
  label: string;
  value: string;
};

type DetailGridProps = {
  items: DetailGridItem[];
};

export function DetailGrid({ items }: DetailGridProps) {
  return (
    <Card>
      <CardContent sx={{ p: { xs: 3, sm: 4 } }}>
        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: { xs: "1fr", sm: "1fr 1fr" },
            gap: 3,
          }}
        >
          {items.map((item) => (
            <Stack key={item.label} spacing={0.5}>
              <Typography variant="caption" color="text.secondary">
                {item.label}
              </Typography>
              <Typography sx={{ fontWeight: 600 }}>{item.value}</Typography>
            </Stack>
          ))}
        </Box>
      </CardContent>
    </Card>
  );
}
