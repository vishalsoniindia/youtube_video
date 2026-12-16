# Location Capture Test Page

Link : https://vishalsoniindia.github.io/youtube_video/

A mobile-friendly page that captures a visitor's GPS location (with their
explicit permission) and appends it to a Google Sheet via a Google Apps
Script Web App.

Files:
- `index.html` — the frontend (plain HTML/CSS/JS, no frameworks).
- `Code.gs` — the Apps Script backend (`doPost`).

---

## 1. Create the Apps Script

`Code.gs` writes to a specific spreadsheet **by ID** (`SHEET_ID` at the top of the
file), so the script does not need to be bound to the sheet. The ID is already set to
your sheet:
`1-C-LzKQG_vmWjwANbCe2-kkPliw_5LgCPZIhBK7bY14`.

You can create the script either way:

- **Standalone (simplest):** go to <https://script.google.com> → **New project**.
- **Or bound:** open the target sheet → **Extensions → Apps Script**.

Then:
1. Delete the default `Code.gs` contents and paste this repo's `Code.gs`.
2. **Save** (💾).
3. (Optional) To write to a specific tab rather than the first one, set
   `SHEET_NAME` at the top of `Code.gs` to that tab's name.

> Make sure you're signed in to Apps Script with a Google account that has **edit
> access** to that sheet — the script writes as *you* (Execute as: Me).

## 2. Deploy the Apps Script as a Web App

1. In the Apps Script editor, click **Deploy → New deployment**.
2. Click the gear ⚙ next to "Select type" → **Web app**.
3. Set:
   - **Description:** anything (e.g. "location capture v1")
   - **Execute as:** **Me** (your account)
   - **Who has access:** **Anyone**
4. Click **Deploy**.
5. The first time, Google asks you to **authorize access** — approve it. Because the
   script opens a spreadsheet by ID, it requests permission to see and manage your
   spreadsheets; approve it (you may need "Advanced → Go to <project> (unsafe)" for an
   unverified personal script — this is your own script).
6. Copy the **Web app URL**. It ends in `/exec` — this is your endpoint.

> Tip: open that `/exec` URL in a browser. With the included `doGet`, you should
> see "Location capture endpoint is running." — confirms the deploy is live.

## 3. Wire the endpoint into the frontend

In `index.html`, near the top of the `<script>` block, set:

```js
const ENDPOINT = "https://script.google.com/macros/s/XXXX.../exec";
```

Paste your `/exec` URL.

## 4. Host `index.html` on GitHub Pages (HTTPS)

Geolocation requires a secure context (HTTPS). GitHub Pages provides it.

1. Create a GitHub repo and add `index.html` to it (root of the repo is fine).
2. Push to GitHub.
3. In the repo: **Settings → Pages**.
4. Under **Build and deployment → Source**, choose **Deploy from a branch**.
5. Branch: `main` (or your default), folder: `/ (root)`. Click **Save**.
6. Wait ~1 minute. GitHub shows the live URL, e.g.
   `https://<username>.github.io/<repo>/`.
7. Open that URL — on your phone for the best test — and tap **Use my location**.

---

## Troubleshooting

**No rows appear in the sheet**
- Confirm `ENDPOINT` in `index.html` is the `/exec` URL (not the `/dev` editor URL, not ending in `/edit`).
- Confirm the deployment's **Who has access** is **Anyone**.
- Open the `/exec` URL directly in a browser — if you don't see the running message, the deploy or auth is wrong; redeploy.
- Because the page uses `mode: "no-cors"`, the browser cannot read the response, so a sheet write can fail silently. Check the **Apps Script → Executions** log for errors.

**Redeploying after a code change**
- Editing `Code.gs` does **not** update the live `/exec` automatically for the stable URL.
- Go to **Deploy → Manage deployments → (your deployment) → Edit (✏) → Version: New version → Deploy**. This keeps the same `/exec` URL but runs your new code.
- Only **New deployment** gives a brand-new URL (you'd then have to update `ENDPOINT`).

**Permission prompts**
- The browser asks for location permission on the first tap. If the user picks "Block", the page shows how to re-enable it via the 🔒 lock icon in the address bar.
- On iOS Safari, location also requires **Settings → Privacy & Security → Location Services → Safari Websites** to be allowed.

**Testing on a phone**
- Use the HTTPS GitHub Pages URL (location won't work over plain `http://` except on `localhost`).
- Go outdoors or enable Wi-Fi for a better GPS fix; indoors accuracy can be well over 100 m (the page warns when accuracy > 100 m).
- Pull-to-refresh and tap again if you change permission settings mid-session.
