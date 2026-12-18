# Deploying Level UP

Three services: **Supabase** (database + sign-in), **Render** (the API in `backend/`), **Vercel** (the website).
Do them in this order. Nothing here is tried yet on real services, so tick the checks as you go.

## 1. Supabase (new project)
1. Create a project (note the database password). Region close to you; use the same region for Render.
2. **Settings > API:** copy the **Project URL**, the **anon public** key and the **service_role** key (secret: only ever goes on Render).
3. **Settings > Database > Connection string:** choose **Session pooler** (Render cannot reach the direct host: it is IPv6 only). Change the start to `postgresql+psycopg://` so it looks like
   `postgresql+psycopg://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres`. Do not use the Transaction pooler (port 6543): it breaks the row locks.
4. **Authentication > Providers:** Email is on. Keep "Confirm email" on.
5. **Authentication > URL Configuration:** set **Site URL** to your Vercel address, and add `https://YOUR-SITE.vercel.app/**` to **Redirect URLs** (sign-up confirmation goes to `/`, password reset to `/reset`). You can do this after step 3.
6. **Authentication > Rate limits / SMTP:** the built-in mail sender allows only a few emails an hour. Fine for you alone; add your own SMTP before inviting others.

## 2. Render (the API)
1. Make a VAPID key pair: `cd backend && uv run python -m app.vapid_keys`. Make a tick secret: any long random string.
2. Render dashboard > **New > Blueprint** > pick this repo (`render.yaml` is at the root). Fill in the empty variables:

| Variable | Value |
|---|---|
| `DATABASE_URL` | the Session pooler string from step 1.3 |
| `SUPABASE_URL` | the Project URL |
| `SUPABASE_SERVICE_KEY` | the service_role key |
| `CORS_ORIGINS` | your Vercel address, no trailing slash (add it after step 3 and redeploy) |
| `VAPID_PUBLIC_KEY` / `VAPID_PRIVATE_KEY` | from step 2.1 |
| `TICK_SECRET` | from step 2.1 |

3. The first deploy creates all tables (migrations run at every start). Check `https://YOUR-API.onrender.com/health` answers `{"status":"ok"}`.
4. Note the API address.

## 3. Vercel (the website)
1. **Add New > Project**, import this repo, framework Next.js (no other settings).
2. Environment variables (Production):
   - `NEXT_PUBLIC_API_URL` = the Render address, no trailing slash
   - `NEXT_PUBLIC_SUPABASE_URL` = the Project URL
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY` = the anon public key
3. Deploy. Go back to Supabase step 1.5 and Render's `CORS_ORIGINS` with the final address.

## 4. The scheduler (push and day ends while the app is closed)
In the Supabase **SQL editor**, with your API address and `TICK_SECRET`:
```sql
create extension if not exists pg_cron;
create extension if not exists pg_net;
select cron.schedule('levelup-tick', '*/5 * * * *', $$
  select net.http_post(
    url := 'https://YOUR-API.onrender.com/internal/tick',
    headers := jsonb_build_object('X-Tick-Secret', 'YOUR TICK_SECRET'),
    timeout_milliseconds := 55000
  );
$$);
```
Check: `select status_code, content from net._http_response order by id desc limit 3;` shows 200 and `{"daysChecked":…}` within 5 minutes.

## 5. Smoke test (computer + phone)
- [ ] Sign up on the computer, confirm the email (the link lands on your site), finish onboarding.
- [ ] Complete a daily quest. Open the site on the phone, sign in: same state.
- [ ] Phone: Profile > Push notifications > Turn on. Menu > Install app (Chrome).
- [ ] Reminder: make a daily quest, set the day end to about 90 minutes ahead (the change starts tomorrow, so wait a day, or ask me for a test shortcut); within 5 minutes of the 2-hour mark a push arrives with the app closed.
- [ ] Skip a day (leave it for a day): open the app, the full penalty and the Daily Report are there.
- [ ] Profile > Export data downloads your file. Forgot password sends a link that opens `/reset`.
- [ ] Last: Profile > Delete account on a throwaway account; then in Supabase the user, rows and subscriptions are gone.

## Costs and limits
Free tiers work. Render's free web service sleeps after about 15 minutes idle; the 5-minute scheduler keeps it awake. Supabase free pauses a project after a week of no activity (the scheduler counts as activity).
