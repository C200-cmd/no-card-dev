# no-card-dev — Free developer resources without a credit card, verified by hand

> Free developer resources you can actually claim **without a credit card** —
> verified by hand, with the card requirements and expiry traps spelled out.
> Plus `keeper.py`, a zero-dependency checker that warns you before your
> free site or domain expires.
>
> [中文说明](README.md)

Most "free resources" lists just copy the official marketing copy. They don't
say whether a card is required, whether a debit card passes, or whether the
freebie gets reclaimed when it expires. This list is different: **every entry
states its verified status and card requirements**, checked 2026-12-14.
Anything not tested by hand is explicitly marked "not tested" — no bluffing.

## Verified list

### Hosting / domains

| Resource | What you get | Card required? | Verified status |
|---|---|---|---|
| [Free-Hosting.org](https://free-hosting.org) | 5 GB space, unlimited bandwidth, free subdomain | **No card**, email signup | ✅ Claimed 2026-12-12, site live; log in periodically to keep it active, DNS may take ~42 hours |
| [DNSHE](https://dnshe.com) free domains | Free second-level domain (e.g. `*.ccwu.cc`), up to 10 years | **No card** | ✅ Registered 2026-12-13, valid until 2036; popular names are taken, avoid pure-number names to pass review |
| [Cloudflare](https://cloudflare.com) free plan | Workers / Pages / DNS / free SSL | **No card** | ✅ In long-term use (the particle demo runs on Workers); don't deploy proxy-type Workers — Trust & Safety will restrict them (tested, unfortunately) |
| [GitHub Pages](https://pages.github.com) + Actions | Static hosting, free CI for public repos | **No card** | ✅ In use; slow from mainland China, consider a Cloudflare mirror |

### GPU / AI APIs

| Resource | What you get | Card required? | Verified status |
|---|---|---|---|
| [ModelScope](https://modelscope.cn) free GPU | 24 GB VRAM Notebook + 100 h AMD campaign GPU | **No card** | ✅ 100 h claimed, unused; AMD instances often fail to start at peak hours — try off-peak |
| [Gemini API free tier](https://aistudio.google.com/api-keys) | Free quota on designated free models | **No card** (don't click "Set up billing") | ✅ Tested, calls succeed; Google AI Pro subscription and API billing are separate — Pro does not include a paid API tier |
| AWS Free plan | Up to ~$160 in credits for completing tasks | Per official verification requirements | ✅ Registered 2026-12-12, EC2/Lambda task credits posted; a Tokyo instance used as VPN was throttled by the ISP, now stopped to save credits |
| Oracle Cloud Always Free | Permanent free ARM server | **Card verification required** | ⚠️ A Bank of China Mastercard debit card passed verification, but account creation failed twice with an "ABC" error; don't retry in a burst |

### Developer membership programs (a GitHub project is enough to apply)

| Program | Benefit | Bar | Status |
|---|---|---|---|
| [Grok for Builders](https://grok.com/builders) | Free Grok Ultra ($200/mo) | **No published star threshold**; needs a Grok account, an X account and GitHub project links; rolling review | Opened 2026-12-04, apply early; a project that actually integrates Grok is more convincing |
| [Codex for Open Source](https://openai.com/form/codex-for-oss/) | ChatGPT Pro for 6 months + API credits | Officially for "widely-used public projects", no published star count; rolling review | Needs your ChatGPT account email + a public repo; apply once you have real users/usage evidence |
| Claude for Open Source | Claude Max for 6 months | High bar: e.g. 5,000+ stars or 1M monthly downloads | Skip for small projects; apply after building real traction |

> Rules change anytime — re-check the official page before claiming or
> applying. Star-farming, top-up resellers and pre-made accounts get caught
> by reviewers and can get you banned; this list doesn't include them.

## keeper.py — free-resource keepalive / expiry checker

Free things die when you forget to renew them: domains expire, hosting gets
reclaimed, certificates lapse. This zero-dependency tool (Python 3.9+
standard library) checks all your free sites' liveness and expiry dates in
one run.

```bash
cp config.example.json config.json   # fill in your sites and expiry dates
python3 keeper.py config.json
```

Sample output (real run):

```
[OK  ] lucklyday.ccwu.cc — https://lucklyday.ccwu.cc/
       HTTP 200 · expires in 3652d (2036-12-13)
[OK  ] luckly.yzz.me — https://luckly.yzz.me/
       HTTP 200
4/4 healthy
```

- Exit 0 means all configured checks passed; 1 means a site is down or an expiry warning requires attention; 2 means invalid configuration (e.g. a missing or empty list, or no URL/expiry). Invalid config is rejected before network requests.
- `--json` for a machine-readable report, `--warn-days N` for a custom
  warning window
- Includes HTTPS certificate expiry checks

### GitHub Actions: offline tests vs. live checks

- By default, the workflow runs offline unit tests every Monday at 01:00 UTC, on pushes to main, and on pull requests. **A passing test job does not mean websites were checked.**
- To check public targets, set `KEEPER_CONFIG_JSON` in repository Settings → Secrets and variables → Actions → Variables using the example JSON structure. Use only URLs, dates, and notes safe to publish: reports print these details and public workflow logs are visible. Never include passwords, tokens, or private targets.
- Select `check_live` for a manual run, or set repository variable `KEEPER_LIVE_CHECKS=true` to enable weekly live checks. An explicitly requested live run fails if its configuration is absent or invalid.
- Check private endpoints locally or in a controlled private workflow; do not commit `config.json`. GitHub schedules can be delayed or skipped, and HTTP/TLS checks do not log into a hosting dashboard or guarantee account keepalive.

Run the offline tests locally:

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Claimed a new no-card resource, or noticed a rule changed? PRs welcome:
please state **whether a card is required, which cards pass, and the date
you tested it**. Mark anything untested as "not tested".

## License

[MIT](LICENSE)

If this helped, a ⭐ keeps the verified statuses coming.
