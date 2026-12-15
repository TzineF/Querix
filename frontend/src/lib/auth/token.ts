"use client";

export async function getAccessToken(): Promise<string> {
  const response = await fetch("/api/auth/token", {
    method: "GET",
    credentials: "include",
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(
      `JWT request failed: HTTP ${response.status}`
    );
  }

  const data = await response.json();

  const token =
    data?.token ??
    response.headers.get("set-auth-jwt");

  if (typeof token !== "string" || !token) {
    throw new Error(
      "JWT endpoint returned no access token."
    );
  }

  return token;
}