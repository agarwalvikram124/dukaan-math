# YouTube upload setup (free, one time, about 10 minutes)

You do these steps (they need your Google login):
1. Go to https://console.cloud.google.com and create a project (e.g. "dukaan-math").
2. APIs & Services > Library > enable "YouTube Data API v3".
3. APIs & Services > OAuth consent screen: User type External, fill the app name, add your own Google account under "Test users".
4. APIs & Services > Credentials > Create credentials > OAuth client ID > type "Desktop app".
5. Copy the Client ID and Client secret into `.env` as YT_CLIENT_ID and YT_CLIENT_SECRET. Never paste them into code or chat.

Then upload (private by default):
    node pipeline/upload.mjs data/video-01.json --file output/video-01.mp4
First run opens a Google sign-in; the login is saved in `.yt-token.json` (git-ignored).
Use `--unlisted` or `--public` when you are happy with it (`--public` asks you to type yes).

Known limits: the daily upload quota is about 6 videos. Videos uploaded through an API project that has not passed Google's audit may be locked to private; if so, switch the video to public in YouTube Studio by hand.
