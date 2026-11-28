export interface ApiResponse<T = any> {
  ok: boolean;
  status: number;
  data: T;
}

export async function apiRequest<T = any>(
  url: string,
  method: "GET" | "POST" | "PUT" | "PATCH" = "GET",
  body?: unknown,
  operatorRole: string = "admin"
): Promise<ApiResponse<T>> {
  const opts: RequestInit = {
    method,
    headers: {
      "Content-Type": "application/json",
      "X-Operator-Role": operatorRole,
    },
  };
  if (body !== undefined) {
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(url, opts);
  const text = await res.text();
  try {
    return { ok: res.ok, status: res.status, data: JSON.parse(text) as T };
  } catch {
    return { ok: res.ok, status: res.status, data: text as unknown as T };
  }
}
