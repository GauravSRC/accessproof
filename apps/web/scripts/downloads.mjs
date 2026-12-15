// Materialize the proposal from the repository's single source of truth.
import { mkdir, readFile, writeFile } from "node:fs/promises";

const output = new URL("../public/downloads/", import.meta.url);
await mkdir(output, { recursive: true });
for (const [extension, signature] of [["pdf", "%PDF-"], ["docx", "PK"]]) {
  const name = "AccessProof_Proposal." + extension;
  const data = await readFile(new URL("../../../docs/" + name, import.meta.url));
  if (!data.subarray(0, signature.length).equals(Buffer.from(signature))) {
    throw new Error("Invalid proposal format in docs/" + name);
  }
  await writeFile(new URL(name, output), data);
}
