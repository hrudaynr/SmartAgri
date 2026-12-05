const LOCAL_API_URL = "http://127.0.0.1:8000";

const PRODUCTION_API_URL =
  "https://smartagri-1-bzov.onrender.com";

export const API_BASE_URL = (
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV ? LOCAL_API_URL : PRODUCTION_API_URL)
).replace(/\/+$/, "");

export function apiUrl(endpoint: string): string {
  const path = endpoint.startsWith("/")
    ? endpoint
    : `/${endpoint}`;

  return `${API_BASE_URL}${path}`;
}