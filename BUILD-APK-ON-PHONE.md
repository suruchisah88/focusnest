# Suru Day Planner — Android APK builder

This package creates a native Android app wrapper for Suru Day Planner using Capacitor. It includes your planner, Focus Mode timer, and native shortcuts that can open selected installed apps (WhatsApp, ChatGPT, Chrome, YouTube and supported calculator packages).

## Build the APK using your Android phone

1. Sign in to GitHub in Chrome and create a new repository named `suru-day-planner`. A public repository is the easiest free option for GitHub Actions.
2. Open the empty repository and choose **Add file → Upload files**.
3. Extract this ZIP on your phone. Upload all files and folders from inside it, including the hidden `.github` folder and the `native` folder. If GitHub hides `.github`, switch Chrome to **Desktop site**.
4. Commit the files to the `main` branch.
5. Open the repository's **Actions** tab. Enable workflows if GitHub asks.
6. Choose **Build Suru Day Planner APK** and tap **Run workflow** if it did not start automatically.
7. Wait for the workflow to finish with a green check. Open the run and download the `suru-day-planner-apk` artifact.
8. Extract that artifact ZIP. Tap `app-debug.apk` and allow installation from Chrome or Files when Android asks.

## What Focus Mode does

- Lets you choose which supported apps appear as shortcuts inside Suru Day Planner.
- Opens those apps from the planner using Android's app launcher.
- Includes a focus countdown timer.
- App shortcuts only work for apps installed on your phone. Calculator package names vary by phone, so a calculator shortcut may not work on every Android device.

**Important Android limitation:** this build does not block or lock other apps at operating-system level. A normal app cannot silently enforce an allowlist across the whole phone. A true kiosk-style lock requires device-owner / managed-device provisioning or a separate, permission-heavy solution. Focus Mode here is an in-app launcher and timer, not a guaranteed phone lock.

## Other notes

- This is a sideloaded debug APK, not a Play Store release. Android may show an unknown-source warning.
- No paid Netlify plan is required. GitHub Actions builds the APK in the cloud; a free GitHub account is needed.
- Your existing browser data is not automatically copied into the APK. Export a backup from the old app and restore it in the new app if you need to move your planner data.
- Cloud sync remains optional and requires your own Supabase project; see `SETUP-CLOUD.md`.
- The existing web app remains at https://surudayplanner.netlify.app. The APK builder contains the updated Suru branding and Focus Mode. To update the live website too, deploy the updated web files separately.
- A signed release APK requires a separate signing setup.
