import type { Analysis, RoadImage } from "./types";

const BASE = import.meta.env.VITE_API_URL ?? ""; // empty = same address as the website
const KEY = "roadvision_token";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

let unauthorizedHandler: () => void = () => {};
export const onUnauthorized = (fn: () => void) => {
  unauthorizedHandler = fn;
};
export const getToken = () => sessionStorage.getItem(KEY);
export const setToken = (token: string | null) =>
  token ? sessionStorage.setItem(KEY, token) : sessionStorage.removeItem(KEY);

async function readError(res: Response): Promise<string> {
  try {
    const detail = (await res.json()).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((e) => e.msg).join("; ");
  } catch {
    /* body was not JSON */
  }
  return `Request failed (${res.status})`;
}

async function request(path: string, init: RequestInit = {}, auth = true): Promise<Response> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (auth && token) headers.set("Authorization", `Bearer ${token}`);
  let res: Response;
  try {
    res = await fetch(BASE + path, { ...init, headers });
  } catch {
    throw new ApiError(0, "Cannot reach the server. Check that the backend is running.");
  }
  if (!res.ok) {
    if (res.status === 401 && auth) unauthorizedHandler();
    throw new ApiError(res.status, await readError(res));
  }
  return res;
}

const json = async <T,>(res: Response) => (await res.json()) as T;

export async function register(email: string, password: string) {
  await request(
    "/api/v1/auth/register",
    { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) },
    false,
  );
}

export async function login(email: string, password: string): Promise<string> {
  const res = await request(
    "/api/v1/auth/login",
    { method: "POST", body: new URLSearchParams({ username: email, password }) },
    false,
  );
  return (await json<{ access_token: string }>(res)).access_token;
}

export const me = async () => json<{ id: number; email: string }>(await request("/api/v1/auth/me"));
export const listImages = async () => json<RoadImage[]>(await request("/api/v1/images"));
export const listAnalyses = async () => json<Analysis[]>(await request("/api/v1/analyses"));

export async function uploadImage(file: File) {
  const body = new FormData();
  body.append("file", file);
  return json<RoadImage>(await request("/api/v1/images", { method: "POST", body }));
}

export const analyze = async (id: number) =>
  json<Analysis>(await request(`/api/v1/images/${id}/analyze`, { method: "POST" }));

export async function getAnalysis(id: number): Promise<Analysis | null> {
  try {
    return json<Analysis>(await request(`/api/v1/images/${id}/analysis`));
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) return null; // not analyzed yet
    throw e;
  }
}

export async function fetchBlob(path: string): Promise<Blob> {
  return (await request(path)).blob();
}
