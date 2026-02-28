# Google Cloud setup (step-by-step)

You need a **Google Cloud project** and **OAuth credentials** so the app can:
- Read your Excel file from **Google Drive**
- Create events (with attendees) in **Google Calendar**

You already have your Excel in Google Drive — that’s the file you’ll use. These steps only set up access.

---

## Step 1: Create a project

1. Open **[Google Cloud Console](https://console.cloud.google.com/)** and sign in with the same Google account you use for Drive and Calendar.
2. At the top, next to “Google Cloud”, click the **project dropdown** (it may say “Select a project” or show a project name).
3. Click **“New Project”**.
4. Enter a name (e.g. **Reminders App**), leave organization as “No organization” if you don’t use Workspace, then click **Create**.
5. Wait a few seconds, then **select this new project** from the same dropdown so you’re working inside it.

---

## Step 2: Enable Drive API and Calendar API

The app needs permission to use two APIs: Drive (to read the Excel) and Calendar (to create events).

1. In the left menu, go to **“APIs & Services”** → **“Library”** (or open: [API Library](https://console.cloud.google.com/apis/library)).
2. In the search box, type **“Google Drive API”**.
3. Click **“Google Drive API”**, then click **“Enable”**.
4. Go back to **“APIs & Services”** → **“Library”** again.
5. Search for **“Google Calendar API”**.
6. Click **“Google Calendar API”**, then click **“Enable”**.

You now have both APIs turned on for your project.

---

## Step 3: Create OAuth 2.0 Desktop client (get Client ID and Secret)

OAuth is how Google lets your app act **as you** (with your permission) to read Drive and create calendar events. For a script running on your PC, you use a **Desktop** OAuth client.

1. In the left menu, go to **“APIs & Services”** → **“Credentials”** (or open: [Credentials](https://console.cloud.google.com/apis/credentials)).
2. Click **“+ Create Credentials”** at the top.
3. Choose **“OAuth client ID”**.
4. If you see “Configure consent screen”:
   - Click it. Choose **“External”** (unless you have a Workspace org), then **Create**.
   - **App name**: e.g. **Reminders App**. **User support email**: your email. **Developer contact**: your email.
   - Click **“Save and Continue”**. On “Scopes” click **“Save and Continue”**.
   - On **“Test users”**: click **“+ Add users”** and add the **exact Google account email** you use for Drive/Calendar (the one you’ll sign in with). Then **“Save and Continue”** → **“Back to Dashboard”**.  
     *(If you skip this, you’ll later see “Access blocked: ... has not completed the Google verification process.”)*
5. Again: **“+ Create Credentials”** → **“OAuth client ID”**.
6. **Application type**: choose **“Desktop app”**.
7. **Name**: e.g. **Reminders Desktop**.
8. Click **“Create”**.
9. A popup shows your **Client ID** and **Client secret**.  
   - Click **“Download JSON”** if you want a file, or just **copy both values**:
     - **Client ID** — long string ending in `.apps.googleusercontent.com`
     - **Client secret** — shorter string

---

## If you see “Access blocked: … has not completed the Google verification process”

Your app is in **Testing** mode. Only accounts listed as **Test users** can sign in. Add your account:

1. In [Google Cloud Console](https://console.cloud.google.com/) → select your project.
2. Go to **APIs & Services** → **OAuth consent screen**.
3. In the **Test users** section, click **“+ ADD USERS”**.
4. Enter the **Google account email** you use to sign in (the one that got “Access blocked”).
5. Click **Save**.

Then try signing in again. You don’t need to complete Google’s full app verification for personal use — Test users are enough (up to 100).

---

## Step 4: Put them in your app

1. In the **Reminders** folder, copy `.env.example` to a new file named **`.env`**.
2. Open **`.env`** and set:
   - `GOOGLE_CLIENT_ID=` then paste your **Client ID** (no quotes needed).
   - `GOOGLE_CLIENT_SECRET=` then paste your **Client secret**.
3. Save the file.  
   **Do not** commit `.env` or share it — it’s in `.gitignore` so it stays local.

---

## Summary

| Step | What you did |
|------|------------------|
| 1 | Created a Google Cloud **project**. |
| 2 | **Enabled** Google Drive API and Google Calendar API. |
| 3 | Created an **OAuth 2.0 Desktop** client and copied **Client ID** and **Client secret**. |
| 4 | Put Client ID and Client secret in **`.env`** in the Reminders folder. |

After this, when you run:

```bash
python3 main.py <your_drive_file_id>   # replace with your actual Drive file ID
python3 main.py 1l7I8I-q_1Hz0eB34D4Ahu9GZj4heed81jKbLY9uxg5w
```

Or use the file name: `python3 main.py --file "YourExcel.xlsx"`. The app will open a browser once so you can sign in and allow access to Drive and Calendar. Then it can read your Excel from Drive and create the reminders in your calendar.

---

## Finding your Excel file ID (optional)

If you want to use the file ID instead of the file name:

1. In [Google Drive](https://drive.google.com), open the folder that contains your Excel file.
2. **Right‑click** the Excel file → **“Get link”** or **“Share”**.
3. If you see a link like `https://drive.google.com/file/d/**1abc...xyz**/view`, the part between `/d/` and `/view` is the **file ID** (e.g. `1abc...xyz`).

Use that as: `python3 main.py 1abc...xyz`
