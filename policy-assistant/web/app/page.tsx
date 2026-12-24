import { redirect } from "next/navigation";
import Wizard from "@/components/Wizard";
import { createClient } from "@/lib/supabase/server";
import { logout } from "./login/actions";

export default async function Page() {
  const supabase = await createClient();
  const claims = supabase && (await supabase.auth.getClaims()).data?.claims;
  if (supabase && !claims) redirect("/login");
  return (
    <div className="page">
      <header className="top">
        <div>
          <p className="brand">정책랩</p>
          <h1>단계별로 진행하기</h1>
        </div>
        {claims && (
          <form action={logout}>
            <span className="sub">{claims.email}</span>
            <button className="button small">로그아웃</button>
          </form>
        )}
      </header>
      <Wizard />
    </div>
  );
}
