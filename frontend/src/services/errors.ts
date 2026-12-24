import { isAxiosError } from "axios";

interface ApiErrorResponse {
  detail?: string;
}

export function getApiErrorMessage(
  error: unknown,
  fallback: string,
): string {
  if (isAxiosError<ApiErrorResponse>(error)) {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string" && detail.length > 0) {
      return detail;
    }
  }

  return fallback;
}
