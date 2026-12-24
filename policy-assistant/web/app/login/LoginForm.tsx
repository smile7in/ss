"use client";

import { useActionState, useState } from "react";
import { login } from "./actions";

export default function LoginForm() {
  const [message, action, pending] = useActionState(login, "");
  const [email, setEmail] = useState(""); // 비밀번호를 틀려도 이메일은 남겨 둔다
  return (
    <form action={action} className="card">
      <h2>로그인</h2>
      <label htmlFor="email">이메일</label>
      <input
        id="email"
        name="email"
        type="email"
        autoComplete="username"
        required
        value={email}
        onChange={(event) => setEmail(event.target.value)}
      />
      <label htmlFor="password">비밀번호</label>
      <input id="password" name="password" type="password" autoComplete="current-password" required />
      {message && (
        <p className="notice warn" role="alert">
          {message}
        </p>
      )}
      <button className="button primary" disabled={pending}>
        {pending ? "확인하는 중…" : "로그인"}
      </button>
    </form>
  );
}
