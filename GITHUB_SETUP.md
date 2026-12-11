# GitHub checklist

The project is ready to publish from this directory (the directory containing
`app.py` and this file).

## Before pushing

1. Review the working tree and confirm there are no secrets or local files to
   include:

   ```bash
   git status --short
   git diff
   ```

2. The `.gitignore` excludes environment files, virtual environments, model
   caches, generated images/history, Gradio data, and the nested `text-to-image`
   working copy. `.env.example` is safe to commit; put real credentials only
   in your local environment or an ignored `.env` file.

   Note: Git does not stop tracking files that were committed before they were
   added to `.gitignore`. Review `git ls-files` for any generated files you
   do not intend to publish.

3. Stage and inspect the exact changes:

   ```bash
   git add -A
   git diff --cached --stat
   git diff --cached
   ```

4. Commit after reviewing the staged diff:

   ```bash
   git commit -m "Prepare text-to-image project for GitHub"
   ```

## Push to GitHub

Check that `origin` points to the repository you intend to update:

```bash
git remote -v
```

If no remote is configured, add your repository URL:

```bash
git remote add origin https://github.com/<username>/<repository>.git
```

If `origin` exists but points to a different repository, update it only after
confirming the correct URL:

```bash
git remote set-url origin https://github.com/<username>/<repository>.git
```

Then push the current `main` branch:

```bash
git push -u origin main
```

Do not publish a Hugging Face token. If you later configure GitHub Actions or a
deployment service, add `HF_TOKEN` through that service's secret settings.
