export const API = "http://localhost:8001";
export const WEB = "http://localhost:3100";
// Nothing listens here: the browser's calls to it are answered by the tests (e2e-api/auth.ts).
export const FAKE_SUPABASE = "http://127.0.0.1:54399";
export const JWT_SECRET = "e2e-secret-e2e-secret-e2e-secret-0123456789";
export const DB_URL = "postgresql+psycopg://levelup:levelup@localhost:54329/levelup_e2e";
