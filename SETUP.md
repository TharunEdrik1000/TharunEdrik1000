# THARUN.EXE

Open Preview.html locally alongside demo/ to see simulated data. Both are ignored by Git. The initial README includes only the header, stack and repository link.

## New profile
Create an empty public GitHub repository named TharunEdrik1000 under TharunEdrik1000. Leave README initialization off. Open PowerShell in the extracted folder containing build.py and run

    git init -b main
    git add .
    git commit -m "Launch THARUN.EXE"
    git remote add origin https://github.com/TharunEdrik1000/TharunEdrik1000.git
    git push -u origin main

## Existing profile
Clone the existing repository first and back up your README. Copy build.py, theme.json, assets and .github/workflows/profile.yml into the clone. Review any conflicts. Commit and push to main. The workflow replaces README.md and generated SVGs. Adjust the workflow branch if needed.

## Refresh
Check Actions → Refresh HUD. Run manually on the default branch if needed. The job uses the automatic GitHub token and needs permission to push to that branch. If branch protection prevents updates, run locally with an authenticated GitHub CLI in PowerShell and commit via your usual pull request process.

    $env:GH_TOKEN = gh auth token
    py build.py --live
    Remove-Item Env:GH_TOKEN

Use Python 3.10+ with no extra packages. Never commit a token. A failed API request leaves the previous published profile in place.

## Customize
Edit active in theme.json to mono, gold, ice or violet. Palette order is background, lines, secondary and primary. Keep seven short stack labels. Set priority to preferred repo names. Remaining slots use recently pushed public originals, excluding archived projects and the profile itself. Stats include all owned public repos including forks. Activity uses GitHub’s rolling contribution calendar visible to the token. Tower heights use logarithmic scaling. Signal Run collects active days in a winding path. Static SVG viewers may freeze the animation.

Run py build.py --demo to refresh the local sample preview after edits. Push theme.json to regenerate the live profile. Running without flags resets the local README to its initial state.
