import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";
import { cookieOptions, supabaseConfig } from "./config";

/** 서버에서 쓰는 Supabase 연결. 요청마다 새로 만든다. 아직 연결 전이면 null. */
export async function createClient() {
  if (!supabaseConfig) return null;
  const store = await cookies();
  return createServerClient(supabaseConfig.url, supabaseConfig.key, {
    cookieOptions,
    cookies: {
      getAll: () => store.getAll(),
      setAll(items) {
        try {
          items.forEach(({ name, value, options }) => store.set(name, value, options));
        } catch {
          // 화면을 그리는 중에는 쿠키를 쓸 수 없다. proxy.ts가 대신 갱신한다.
        }
      },
    },
  });
}
