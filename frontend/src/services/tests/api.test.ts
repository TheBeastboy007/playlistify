import { describe, it, expect, vi } from "vitest";
import api from "../api";

describe("api interceptor", () => {
  it("attaches Authorization header when token present", async () => {
    // Mock Zustand store
    vi.mock("@/store/authStore", () => ({
      useAuthStore: { getState: () => ({ accessToken: "test-token" }) },
    }));

    const config = api.interceptors.request// @ts-ignore
    .handlers[0]
      .fulfilled({ headers: {} });

    expect(config.headers.Authorization).toBe("Bearer test-token");
  });
});