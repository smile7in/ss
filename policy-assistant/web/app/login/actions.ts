"use server";

import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

const MESSAGES: Record<string, string> = {
  invalid_credentials: "이메일 또는 비밀번호가 맞지 않아요.",
  email_not_confirmed: "아직 확인되지 않은 이메일이에요. 확인 메일을 먼저 눌러 주세요.",
  over_request_rate_limit: "너무 여러 번 시도했어요. 잠시 뒤에 다시 해 주세요.",
};

export async function login(_previous: string, form: FormData): Promise<string> {
  const email = String(form.get("email") ?? "").trim();
  const password = String(form.get("password") ?? "");
  if (!email || !password) return "이메일과 비밀번호를 모두 적어 주세요.";

  const supabase = await createClient();
  if (!supabase) return "아직 로그인을 연결하지 않았어요.";
  const { error } = await supabase.auth.signInWithPassword({ email, password });
  if (error) return MESSAGES[error.code ?? ""] ?? "지금은 로그인할 수 없어요. 잠시 뒤에 다시 해 주세요.";
  redirect("/");
}

export async function logout() {
  const supabase = await createClient();
  await supabase?.auth.signOut({ scope: "local" });
  redirect(supabase ? "/login" : "/");
}
