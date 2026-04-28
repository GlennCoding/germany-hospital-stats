import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { NextResponse } from "next/server";

export async function GET() {
  const filePath = join(process.cwd(), "geo", "germany-states.geojson");
  const fileContents = await readFile(filePath, "utf8");

  return new NextResponse(fileContents, {
    headers: {
      "content-type": "application/geo+json; charset=utf-8",
      "cache-control": "public, max-age=3600",
    },
  });
}
