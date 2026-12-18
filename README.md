# Jobs and Fellowships

An original responsive, static opportunities directory for GitHub Pages. Built with HTML, CSS and vanilla JavaScript. Inspired by the broad editorial category structure of research opportunity sites, not a copy of their code or content.

## Publish on GitHub Pages
1. Create a public repository named `YOUR_USERNAME.github.io` (replace YOUR_USERNAME with your GitHub username). Or use another repository name for a project site.
2. Upload the **contents of this folder** to the repository root, not the ZIP itself. Ensure `index.html` is at the root.
3. Commit files to `main`.
4. Go to **Settings > Pages > Build and deployment > Source: Deploy from a branch**; choose `main`, `/(root)`, then **Save**.
5. Your user site will appear at `https://YOUR_USERNAME.github.io/`. A project repository will appear at `https://YOUR_USERNAME.github.io/REPOSITORY_NAME/`.

## Before launch (required)
- Replace `YOUR_EMAIL@example.com` in `index.html` and `privacy.html` with a real contact email.
- Edit `opportunities.js`: **all six entries are fictional examples**. Replace them with verified live opportunities, official application links, correct deadlines, and dates. Remove the demo warning in `index.html` only when all entries are real.
- Set up a mailing list with a provider such as Mailchimp, Buttondown or Brevo; replace the `subscribeLink` email link with your hosted signup form URL. No newsletter database is included.
- Customize `privacy.html` for your actual data practices and jurisdiction before collecting information or installing ad/analytics scripts.
- Add your own brand, favicon, social links, and editorial policy. Avoid copying third-party images, logos, listings, or articles.

## Adding an opportunity
Edit `opportunities.js`, add an object inside the array:
```js
{title:'Verified title',type:'PhD',institution:'Real institution',location:'Country',region:'Europe',deadline:'YYYY-MM-DD',description:'Original summary',url:'https://official-application-page.example',sponsored:false}
```
Allowed `type`: PhD, Postdoc, Faculty, Scholarship, Research job, Grant.
Allowed `region`: Europe, Africa, Americas, Asia-Pacific, Global.
Only use a genuine official URL. The site shows no application link for an empty URL. Remove expired entries promptly. Set `sponsored:true` only for paid placements, and disclose the commercial relationship.

## Advertising
- Sidebar and promotional area are visual **placeholders**, not live ads or a payment system.
- Sell sponsored placements manually using the contact email, with clear labels and written terms. Consider a published media kit once you have traffic data.
- For Google AdSense, apply after publishing substantial original content, a working privacy policy, navigation, and verified listings. Approval is not guaranteed. Add network code only after approval and comply with privacy/cookie obligations.
- Static GitHub Pages cannot securely process card payments, accept submissions, send automated email or run a database by itself. Use a trusted hosted form, payment provider and mailing-list service for those capabilities. Never put secret API keys in frontend files.

## Files
- `index.html`: homepage and site sections
- `styles.css`: responsive design
- `script.js`: filters, search and menu
- `opportunities.js`: editable opportunity data
- `privacy.html`: privacy notice draft

No external libraries or build step needed. Open `index.html` locally to preview.

## Daily automated updates (new)
A GitHub Actions workflow at `.github/workflows/daily-opportunities.yml` runs daily at 12:23 UTC (approximately 7:23 a.m. Colombia). It reads `automation/sources.json`, downloads the configured RSS feeds, categorizes relevant postings, avoids duplicate URLs, removes entries more than 35 days old, and commits the updated `opportunities.js`. It publishes at most 12 new entries per day and keeps at most 80.

The included example feed is **Academic Keys Sciences RSS**. Check that reuse of its short excerpts is permitted and that its feed continues working; add official university feeds that permit republication. The automation **does not independently verify deadlines, funding or whether a vacancy is still open**. It labels deadlines as "Check official posting". A 35-day retention window is not proof that a listing is active. Always monitor quality and link to the source.

To turn on the automation: upload all files including the hidden `.github` folder, open your repository's **Actions** tab, enable workflows if prompted, choose **Update opportunity listings**, and click **Run workflow** to test. In **Settings > Actions > General > Workflow permissions**, allow **Read and write permissions** if commits are denied. The workflow requires the default branch and may be delayed or disabled after repository inactivity.

### Optional AI-written summaries
In **Settings > Secrets and variables > Actions**, add a repository secret named `OPENAI_API_KEY` with your own API key. The script then calls the AI API to paraphrase feed excerpts. This can incur usage charges and is not required: without the key, the site still updates using trimmed feed descriptions. Never commit an API key. Review AI summaries periodically for factual accuracy. The model is configurable via `AI_MODEL` in the workflow.

### Content controls
- Edit `automation/sources.json` to add or disable RSS sources. Only use sources you are allowed to syndicate and that offer HTTPS feeds.
- The updater is conservative: only titles matching research/job category keywords are included. Some relevant vacancies may be missed; unrelated ones may still appear.
- It does not scrape arbitrary webpages, fabricate details, submit applications, or guarantee daily new vacancies.
- If a feed fails, existing entries remain until the 35-day retention limit. Check workflow logs periodically.
- The static site has no moderation dashboard or live API. For strict publication verification, add an approval queue before making entries public.

## IMPORTANT: strict verified mode overrides the earlier RSS instructions
The latest version uses `automation/STRICT_SETUP.md` and **does not use the example Academic Keys RSS feed or AI summarization**. The old RSS/AI instructions above describe an earlier prototype and are superseded. The configured sources list starts empty intentionally, and `opportunities.js` starts empty. No vacancy will appear until a permitted structured employer feed with explicit future deadline and `open` status is configured. Closed-by-date vacancies are removed daily. Early closure requires official API status reconciliation or manual checks.
