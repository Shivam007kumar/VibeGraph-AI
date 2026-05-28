import { NextResponse } from "next/server";

const AGENT_URL =
  "https://api.neo4j.io/v2beta1/organizations/0f3578df-d37e-4d4c-9e65-34ab185cf90d/projects/0f3578df-d37e-4d4c-9e65-34ab185cf90d/agents/091a7fd0-2afc-4acc-a291-6ac40bf99d20/invoke";

// In-memory OAuth token cache
let cachedToken: string | null = null;
let tokenExpiresAt = 0;

async function getBearerToken(): Promise<string> {
  const id = process.env.NEO4J_AGENT_CLIENT_ID;
  const secret = process.env.NEO4J_AGENT_CLIENT_SECRET;
  if (!id || !secret) throw new Error("Missing NEO4J_AGENT_CLIENT_ID / NEO4J_AGENT_CLIENT_SECRET in .env.local");

  if (cachedToken && Date.now() < tokenExpiresAt - 60_000) return cachedToken;

  console.log("[agent] Fetching new Bearer token…");
  const res = await fetch("https://api.neo4j.io/oauth/token", {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
      Authorization: `Basic ${Buffer.from(`${id}:${secret}`).toString("base64")}`,
    },
    body: "grant_type=client_credentials",
  });

  if (!res.ok) throw new Error(`Auth failed: ${res.status} ${await res.text()}`);
  const data = await res.json();
  cachedToken = data.access_token;
  tokenExpiresAt = Date.now() + data.expires_in * 1000;
  return cachedToken as string;
}

export async function POST(req: Request) {
  try {
    const { sessionId, message } = await req.json();
    if (!message) return NextResponse.json({ error: "message required" }, { status: 400 });

    const token = await getBearerToken();
    console.log("[agent] Invoking Aura Agent…");

    const agentRes = await fetch(AGENT_URL, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId ?? "default", input: message }),
    });

    if (!agentRes.ok) {
      const txt = await agentRes.text();
      console.error("[agent] Error:", agentRes.status, txt);
      return NextResponse.json({ error: `Agent error: ${agentRes.status}` }, { status: 500 });
    }

    const data = await agentRes.json();
    // Extract and concatenate ALL plain text replies from the nested content array
    const reply =
      data?.content
        ?.filter((c: any) => c.type === "text")
        ?.map((c: any) => c.text)
        ?.join("\n\n") ??
      data?.message ??
      JSON.stringify(data);

    return NextResponse.json({ message: reply });
  } catch (err: any) {
    console.error("[agent] Route error:", err);
    return NextResponse.json({ error: err.message }, { status: 500 });
  }
}
