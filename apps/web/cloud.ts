// Only publishable credentials belong in a browser build. Leave both unset
// to serve the entire public presentation without contacting a cloud service.
function configuration() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key?.startsWith("sb_publishable_") || !URL.canParse(url)) return null;
  const project = new URL(url);
  if (project.protocol !== "https:" || project.username || project.password) return null;
  return { origin: project.origin, key };
}
export const cloud = configuration();
