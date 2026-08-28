import type { ResearchResponse } from "../definitions";

// const API_BASE_URL = "http://localhost:8000";
const API_BASE_URL = "https://ai-powered-demand-forecasting.onrender.com"

export async function conductResearch(
  question: string
): Promise<ResearchResponse> {
  const response = await fetch(
    `${API_BASE_URL}/research`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        question,
      }),
    }
  );

  if (!response.ok) {
    let errorMessage =
      "Failed to conduct research.";

    try {
      const errorData = await response.json();

      if (typeof errorData?.detail === "string") {
        errorMessage = errorData.detail;
      } else if (
        typeof errorData?.message === "string"
      ) {
        errorMessage = errorData.message;
      }
    } catch {
      // Response was not valid JSON.
    }

    throw new Error(
      `${errorMessage} (HTTP ${response.status})`
    );
  }

  const data = await response.json();

  return data as ResearchResponse;
}