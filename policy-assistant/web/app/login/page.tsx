import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import LoginForm from "./LoginForm";

export default async function LoginPage() {
  const supabase = await createClient();
  if (!supabase || (await supabase.auth.getClaims()).data?.claims) redirect("/");
  return (
    <div className="page narrow">
      <header>
        <p className="brand">청년 정책 기획을 위한</p>
        <h1>정책랩</h1>
      </header>
      <LoginForm />
      <p className="sub">등록된 사람만 쓸 수 있어요.</p>
    </div>
  );
}
