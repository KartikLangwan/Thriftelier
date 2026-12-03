# Website

Static site for Thriftelier, served by GitHub Pages from this `docs/` folder. No build step.

## Turn on GitHub Pages

1. Repository → **Settings → Pages**.
2. **Source:** Deploy from a branch. **Branch:** the default branch, folder **/docs**. Save.
3. The site appears at `https://kartiklangwan.github.io/Thriftelier/` within a minute or two.

## Custom domain

1. At your DNS provider:
   - subdomain (e.g. `thriftelier.example.com`): a **CNAME** record pointing to `kartiklangwan.github.io`
   - apex domain (e.g. `example.com`): **A** records to `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (and AAAA `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`)
2. Settings → Pages → **Custom domain**: enter the domain and save. GitHub writes a `CNAME` file into this folder; keep it.
3. Tick **Enforce HTTPS** once the certificate is issued.
4. Update the homepage links in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `package.json` and the README to the new domain.

## Check before publishing

```bash
python3 ../skills/thriftelier/scripts/slop_check.py index.html styles.css --tokens styles.css
python3 ../skills/thriftelier/scripts/contrast.py styles.css
```
