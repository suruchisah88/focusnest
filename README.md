# Suru Day Planner — clean rebuild

A dark, mobile-first Android planner built with plain HTML, CSS and JavaScript. The core planner has no startup network dependencies and works offline after installation.

## Features
- Daily task planner with due dates, times, completion and delete
- Study subjects and study-session logging
- Focus timer and quick links to common apps
- Habit tracker with daily check-ins
- Monthly calendar
- Notes and goals with progress
- Basic analytics
- Local device storage, JSON backup export/import
- Optional Supabase sign-in hook (requires a Supabase project and planner_data table)

## Build Android APK
Run the GitHub Actions workflow **Build Suru Day Planner APK**. Download the `suru-day-planner-apk` artifact or the latest release asset.

The existing `main` branch is retained as a backup. This clean implementation is developed on `clean-rebuild`.
