# Daymark — complete study planner

This is a responsive installable web app (PWA) that works on Android phones and laptops. It includes:

- Dashboard with daily progress
- Task list (add, complete, dates, times, subjects)
- Subject library
- Study session logging and study-time analytics
- Habit tracker with daily history and completion percentages
- Monthly calendar showing tasks and study sessions
- Notes
- Daily/weekly/monthly goals with manual progress controls
- Browser notifications while the app is open
- Local data persistence, JSON backup and restore
- Optional Supabase cloud account and sync

## Start using it

You can host this folder on any static HTTPS host. For local testing, run a local web server from this folder, for example:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.

The app saves changes in the current browser automatically. No account is required for local use.

## Install on Android

1. Publish the folder to an HTTPS static host (for example Netlify, Cloudflare Pages or GitHub Pages).
2. Open the deployed HTTPS URL in Chrome on Android.
3. Open Chrome's menu and choose **Install app** or **Add to Home screen**.
4. Daymark will appear as an app icon and open in its own window.

On a laptop, open the same deployed URL in Chrome or Edge. You can install it from the browser's install icon/menu where supported.

## Enable cloud sync (optional, requires your own Supabase project)

1. Create a project at https://supabase.com.
2. Open SQL Editor and run the contents of `supabase.sql`.
3. In Authentication → URL Configuration, add your deployed app URL to the allowed redirect URLs.
4. Open Daymark → Settings → Cloud & Devices.
5. Enter your Supabase Project URL and anon/public key, then select Connect cloud.
6. Enter your email when prompted and open the sign-in link on the same device/browser.

The app stores one JSON planner document per signed-in user in `planner_data`. Row Level Security restricts each user to their own row. When you sign in on a second device with the same account, it loads the saved planner data.

**Important:** Cloud sync requires the Supabase table and authentication setup above. This ZIP does not contain a shared cloud account or database. Do not put a Supabase service-role key in the browser.

## Notes / limitations in this release

- Reminders are checked while the app is open. Reliable reminders while the app is closed require push notifications and a server-side scheduler, which are not included.
- Data is local to each browser until cloud sync is configured.
- The app is installable as a PWA, not a Play Store APK. A Play Store package would require a separate Android packaging and signing step.
- Google Fonts and Supabase's hosted JavaScript module need internet access; core planner data and interface are cached for offline use after first load.
