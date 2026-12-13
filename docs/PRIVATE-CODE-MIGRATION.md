# Private code plan
Today: repo PUBLIC because free GitHub Pages requires public repo; hourly Actions hunt commits deals.
To privatize without breaking live site:
1. Deploy same repo to Vercel (Hobby free; commercial use needs Vercel Pro $20/mo when ads/affiliate revenue starts).
2. Verify Vercel URL serves site + data/deals.json updates (Actions still commits hourly; Vercel auto-deploys on push if git-linked, works with private repo).
3. Point domain (dealpulsedeals.com) at Vercel.
4. `gh repo edit Sangeeth-Talluri/dealpulse --visibility private` — Pages URL dies, Vercel URL lives.
Blocker/tap: Vercel project creation via connector failed earlier; owner import at vercel.com/new (2 min, select dealpulse repo) OR approve connector retry. Do NOT privatize before step 2 verified.
Attempted Dec 12: Vercel create_git_project failed — "To link a GitHub repository, you need to install the GitHub integration first." Owner tap: vercel.com/new → import Sangeeth-Talluri/dealpulse (installs GitHub app) → verify URL → then privatize. Repo stays PUBLIC until then so live site never breaks.
