# Push this project to GitHub

The repo is initialized and the initial commit is done. To push to GitHub:

## 1. Create a new repository on GitHub

- Go to [github.com/new](https://github.com/new)
- Repository name: e.g. `reminders` or `drive-calendar-reminders`
- Leave it **empty** (no README, no .gitignore)
- Create the repository

## 2. Add the remote and push

In a terminal, from the **Reminders** folder, run (replace `YOUR_USERNAME` and `YOUR_REPO` with your GitHub username and repo name):

```bash
cd "c:\Users\raparab\Documents\Rajesh\Cursor\Reminders"

git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

If you use SSH:

```bash
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

## 3. Optional: set your Git identity

If you want to fix the committer name/email for future commits:

```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

---

**Note:** `.env`, `token.json`, `reminder_emails.txt`, and `credentials.json` are in `.gitignore` and are **not** pushed (keeps your secrets safe).
