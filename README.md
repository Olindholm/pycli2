# Documentation site

This branch contains the code which builds the documentation site of
[pycli2](https://github.com/Olindholm/pycli2). It shares no history with `master`, and must never be
merged into it. The built site is **not** stored here, nor in any other branch.

The documentation of every release is published to GitHub Pages:

| Path             | Content                                        |
| ---------------- | ---------------------------------------------- |
| `/`              | Redirects to `/latest/`                        |
| `/latest/`       | Copy of the newest version                     |
| `/vX.Y.Z/`       | Documentation of that release                  |
| `/versions.json` | List of versions, used by the version selector |
| `/versions.js`   | The version selector, used by all versions     |

## How it works

The workflows are on `master`.

1. `python-2-deploy.yml` builds the documentation of a release, and attaches it to the GitHub release
   as `docs-X.Y.Z.tar.gz`. It then triggers `python-3-gh-pages.yml`.
2. `python-3-gh-pages.yml` downloads the archives of **all** releases, checks out this branch, and runs
   `build_docs_site.py` to combine them into one site.
3. The site is deployed, replacing the previous one. If anything fails, the previous one stays up.

The version selector is added when the site is built, rather than by Sphinx. All versions therefore
have the same selector, including those released before it existed. Changing it does not require
rebuilding old documentation, only running `python-3-gh-pages.yml` again.

All links are relative, so the site works both at `github.io/pycli2/` and on a custom domain.

### Making changes

Open a pull request against `gh-pages`. Merging it does not update the site. That happens at the next
release, or by running `python-3-gh-pages.yml` manually on `master`.

The workflow on `master` runs `python build_docs_site.py <archives> <site>` in the root of this branch.
Changing that interface requires a change to both branches.

### Why a separate branch?

To keep `master` about the package. The downside is that the workflow and the script it runs are on
different branches, and are thus not reviewed and tested together.

### Why not deploy from a branch?

GitHub Pages can also serve files committed to a branch. We use GitHub Actions instead, so that
generated files stay out of git, and the entire site can be rebuilt at any time. A fix to the version
selector then applies to all versions, without rewriting committed files.

### Why GitHub Pages?

It is free for public repositories and needs no server, certificates or deploy keys to be maintained.
The price is the limitations below. Should they become a problem, the output of `build_docs_site.py`
is plain static files that any web server can host. With a custom domain, such a move is only a DNS
change and links keep working.

## Limitations

The limits are listed in the
[GitHub documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).
Sizes were measured on v0.1.22.

### No support for versions: solved

A deployment replaces the entire site, so each one has to include every version. We rebuild the site
from the archives in the GitHub releases, so there is no second copy to keep in sync.

### Max 1 GB site: mitigated

A version is 10 MB, of which only 0.1 MB is our content. The rest is the Sphinx theme, mostly fonts
in several formats. We remove the legacy formats and keep `woff2`, which all current browsers support.

| Approach                          | Per version | Versions that fit in 1 GB |
| --------------------------------- | ----------- | ------------------------- |
| Everything                        | 10 MB       | ~100                      |
| **Without legacy fonts (used)**   | 2.3 MB      | ~440                      |
| Also sharing fonts among versions | ~0.4 MB     | ~2400                     |

At the pace so far (17 versions in 13 months) this lasts for decades. Sharing fonts is not worth the
complexity yet, but is the next step if needed.

The build fails at 800 MB, about 350 versions, so that we find out while there is still margin.

### Max 10 minutes to deploy: mitigated

This only applies to the final deployment step. Downloading and combining the versions is a separate
job, which the limit does not apply to. Keeping the site small also keeps the deployment short.

### Max 100 GB bandwidth per month: accepted

This is a soft limit. Downloading every file of a version is 2.3 MB, so it is enough for more than
40 000 such visitors per month, and normal visits use less. PyPI downloads do not count. We do nothing
about this, and would move to another host if it was ever reached.

### Deployments can not overlap: solved

Two simultaneous deployments could overwrite each other. The workflow's `concurrency` setting runs one
at a time. A waiting run may be replaced by a newer one, which is fine as it includes all releases.

### Releases are the only archive: accepted

Deleting a GitHub release, or its `docs-*.tar.gz`, removes that version from the site at the next
deployment. It can be recreated from the git tag, by building the documentation and attaching it to
the release again.

### Some early versions are missing: accepted

Releases before v0.1.13 have no documentation archive, and are not on the site. Attaching a
`docs-X.Y.Z.tar.gz`, with the built documentation in `html/`, to such a release would add it.

### No server configuration: accepted

GitHub Pages has no access logs, custom headers or server side redirects. We need none of them. The
redirect from `/` is an HTML page.

## Setup

Needed once, in the repository settings:

1. Under _Pages_, set _Source_ to _GitHub Actions_. Not to _Deploy from a branch_, which would publish the
   code in this branch instead of the documentation.
2. Under _Environments_ > _github-pages_, add `master` to the allowed deployment branches. GitHub enabled
   Pages by itself when this branch was first pushed, and then only allowed `gh-pages` to deploy.
   `gh-pages` can be removed from the list.
3. Optionally, use a custom domain:
   1. Verify the domain under _Pages_ in the GitHub **account** settings, so that nobody else can
      claim it for their site.
   2. Set it as custom domain under _Pages_ in the repository settings.
   3. Add a DNS `CNAME` record from it to `olindholm.github.io`.
   4. Enable _Enforce HTTPS_, once GitHub has issued the certificate.

   The `github.io` address then redirects to the custom domain, so existing links keep working.

Release tags do not need to be allowed, since `python-2-deploy.yml` triggers a separate workflow on
`master` to deploy the site.

## Run locally

Build and view the site:

```sh
gh release download v0.1.22 --pattern "docs-*.tar.gz" --dir dist/archives
python build_docs_site.py dist/archives dist/site
python -m http.server --directory dist/site
```

Run the checks:

```sh
pip install -r requirements-dev.txt
pytest
```
