import type { BriefRunResponse, DecodeBriefResponse } from "../types/brief";

const API_BASE_URL = "http://localhost:8001";

async function parseError(response: Response): Promise<never> {
  let message = `Request failed with status ${response.status}`;
  try {
    const payload = await response.json();
    message = payload?.error?.message ?? message;
  } catch {
    // Keep fallback message when response body is not JSON.
  }
  throw new Error(message);
}

export async function decodeBrief(text: string): Promise<DecodeBriefResponse> {
  const response = await fetch(`${API_BASE_URL}/v1/briefs/decode`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });

  if (!response.ok) {
    await parseError(response);
  }

  return response.json() as Promise<DecodeBriefResponse>;
}

export async function getBriefRun(runId: string): Promise<BriefRunResponse> {
  const response = await fetch(`${API_BASE_URL}/v1/briefs/runs/${runId}`);

  if (!response.ok) {
    await parseError(response);
  }

  return response.json() as Promise<BriefRunResponse>;
}
