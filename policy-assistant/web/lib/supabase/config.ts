// 두 값은 화면에 공개되어도 되는 값이다. 비밀 키(sb_secret_…)는 여기에 넣지 않는다.
const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;

/** Supabase를 아직 연결하지 않았으면 null. 이때는 로그인 없이 예시 화면만 보여 준다. */
export const supabaseConfig = url && key ? { url, key } : null;

/** 로그인 쿠키를 화면 쪽 코드가 읽지 못하게 한다. 로그인 처리는 서버에서만 한다. */
export const cookieOptions = { httpOnly: true, secure: process.env.NODE_ENV === "production" };
