# OpenStatus on Railway

Self-host [OpenStatus](https://github.com/openstatusHQ/openstatus) (status pages + uptime monitoring) with one click. Everything runs inside a single Railway project: the database, the dashboard, the status pages, the background workers, the monitoring probe, the scheduler and the Tinybird analytics engine. No external accounts are required to get a working instance.

[![Deploy on Railway](https://railway.com/button.svg)](https://railway.com/new/template/openstatus?utm_medium=integration&utm_source=button&utm_campaign=openstatus)

## What gets deployed

| Service | Built from | Role |
|---|---|---|
| `dashboard` | `dashboard/Dockerfile` (upstream `openstatus-dashboard` image + self-host settings) | Admin UI (public) |
| `status-page` | `status-page/Dockerfile` | Public status pages |
| `server` | `server/Dockerfile` | REST / ConnectRPC / MCP API (public) |
| `workflows` | `workflows/Dockerfile` | Background jobs, alerting, cron endpoints (volume) |
| `private-location` | `private-location/Dockerfile` | Ingest server: receives check results from probes (public, for extra probes) |
| `probe`, `probe-us-west`, `probe-eu-west`, `probe-asia` | `probe/Dockerfile` (upstream `private-location` image) | Monitoring probes in Virginia, California, Amsterdam and Singapore |
| `cron` | `cron/Dockerfile` | Scheduler sidecar + `os-admin` toolbox |
| `libsql` | `libsql/Dockerfile` (upstream `libsql-server` image) | Application database (volume) |
| `db-migrate` | `db-migrate/Dockerfile` (upstream `openstatus-db-migrate` image) | One-shot schema migration (exits when done) |
| `tinybird-local` | `tinybird-local/Dockerfile` (upstream `tinybird-local` image) | Time-series analytics (ClickHouse, volume) |
| `tinybird-deploy` | `tinybird-deploy/Dockerfile` | One-shot job that loads the OpenStatus analytics schema |

The wrapper Dockerfiles are an upstream image plus `ENV` lines, and some also change its user, command or files. They exist because Railway's template generator only keeps variables that reference other services, so every fixed setting (ports, `SELF_HOST`, dummy Upstash values, and so on) lives in the image and the template carries just seven inputs.

All secrets (`AUTH_SECRET`, `CRON_SECRET`, the probe key) are generated at deploy time. The Tinybird tokens are fixed defaults because Tinybird Local only accepts tokens in its own signed format; the service is private-network only. See [Rotate the Tinybird tokens](#rotate-the-tinybird-tokens).

Tinybird Local is the heaviest service (approximately 1.5 GB of billed RAM with its memory limit, file cache included). Plan for a Hobby plan or higher. To keep the monthly bill low, set the options in [Lower the bill](#lower-the-bill) after you deploy.

## First login

1. Wait until `db-migrate` and `tinybird-deploy` show **Completed** and the other services are green. The first deploy takes a few minutes because Railway builds the three helper images.
2. Open the `dashboard` domain and go to `/login`. Enter your email and request a magic link.
3. The link is not emailed. Open the `dashboard` service logs and copy the line that starts with `>>> Magic Link:` into your browser.
4. Create your workspace.

## Spread the probes across regions

The four probes deploy into your project's default region. Move three of them once, in each service's **Settings → Deploy → Region**: `probe-us-west` to US West (California), `probe-eu-west` to EU West (Amsterdam), `probe-asia` to Southeast Asia (Singapore). Railway redeploys them in place. `probe` stays where it is.

## Lower the bill

Railway bills memory by the GB (including Linux file cache) and CPU by the vCPU. A template cannot keep replica limits or Serverless. Railway restarts each service that gets a new limit, and a restart of `tinybird-local` stops the schema load. Thus, when `tinybird-deploy` shows **Completed**, do these steps one time:

1. In **Settings → Deploy → Replica Limits**, set memory and CPU limits on the services:
   - `tinybird-local`: 1.5 GB RAM, 2 vCPU
   - `libsql`: 512 MB RAM, 1 vCPU (limits what a stalled `sqld` process can use; it does not restart it)
   - `status-page`: 512 MB RAM, 1 vCPU
   - `workflows`: 256 MB RAM, 1 vCPU
   - `private-location`: 128 MB RAM, 1 vCPU
   - `probe`, `probe-us-west`, `probe-eu-west`, `probe-asia`, `cron`: 64 MB RAM, 0.5 vCPU
2. In `dashboard`, `server`, and `status-page`, open **Settings → Deploy → Serverless** and select **Enable Serverless** (leave Serverless off on `status-page` if you want no wake-up delay on the first visit after idle, or put Cloudflare caching in front of it).
3. Deploy the staged changes.

With memory limits in place, the kernel evicts file cache before RSS grows. Do not set `tinybird-local` to less than 1.5 GB. With less memory, its API can stop during a start and stay down. Before you upgrade OpenStatus, read [Upgrading](#upgrading).

Railway stops Serverless services after 5 to 10 minutes without HTTP requests and starts them on the next request. Thus, the first HTTP request to a stopped service is slow and can get a 502 error one time.

With these settings, the project uses approximately $23 to $26 of resources each month (or up to $4 more if `status-page` stays awake, and approximately $0.30 less for each regional probe you remove). This estimate uses measurements from the reference project, which has four probes. It assumes that `status-page` sleeps for more than half of the time. Without replica limits, cached file data and uncapped Node heaps push the bill over $45/month.

## Unlock features and connect the probes

Self-hosted workspaces start with empty limits. Run the toolbox once from the `cron` service (Railway CLI, or the service's shell in the dashboard):

```bash
railway ssh -s cron -- os-admin workspaces        # find your workspace id (usually 1)
railway ssh -s cron -- os-admin setup 1           # limits + team plan + registers the probe
```

`setup` registers the four bundled probes as private locations (`railway-us-east`, `railway-us-west`, `railway-eu-west`, `railway-asia`), attaches every existing monitor to all of them, and removes the public regions from those monitors. Probes pick up changes within 10 minutes (redeploy a probe to skip the wait).

When you create a new monitor, tick the locations you want under **Private Locations**. Then untick every public region, because OpenStatus gives each new monitor random public regions. If a monitor has a public region, each probe sends its own alerts and the status page cannot show the monitor as down automatically. `os-admin assign-all <workspace-id>` attaches every monitor to every probe and removes the public regions.

Without public regions, an alert needs at least half of the locations to fail, thus a failure at one of four probes sends no alert.

Prefer the UI? Create a private location under **Settings → Private Locations**, copy its token, and set it as `OPENSTATUS_KEY` on the `probe` service. Railway redeploys the probe automatically.

## Publish a status page

On Railway a status page is served on a hostname, not on a path. After creating a page in the dashboard, map a hostname to it:

```bash
railway ssh -s cron -- os-admin page-domain <slug> <status-page-domain>
```

`<status-page-domain>` is the Railway domain of the `status-page` service, or a custom domain you added to that service under **Settings → Networking**. One hostname per page; for several pages add several custom domains (wildcard domains are supported by Railway) and map each one. The dashboard's "custom domain" form is wired to Vercel and does not work self-hosted, which is why the toolbox exists.

## Page icon

The icon upload in the status page form goes to Vercel Blob storage, which is not part of this stack, so it fails with "No token found". Host the image anywhere (your own site works) and point the page at it:

```bash
railway ssh -s cron -- os-admin page-icon <slug> https://example.com/icon.svg
```

## Optional integrations

Add these variables to the `dashboard` service and Railway redeploys it:

- **GitHub / Google login:** `AUTH_GITHUB_ID`, `AUTH_GITHUB_SECRET`, `AUTH_GOOGLE_ID`, `AUTH_GOOGLE_SECRET`. Callback URLs are `https://<dashboard-domain>/api/auth/callback/github` and `.../google`.
- **Any OIDC provider:** `AUTH_OIDC_ISSUER`, `AUTH_OIDC_ID`, `AUTH_OIDC_SECRET`, optional `AUTH_OIDC_NAME`.
- **Notification emails:** set `RESEND_API_KEY` to a real [Resend](https://resend.com) key. It is referenced by the other services, so change it in one place.
- **AI assistant:** `AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL` (any OpenAI-compatible endpoint whose model supports tool calling).
- **API keys for the public API:** `UNKEY_API_ID` and `UNKEY_TOKEN` on `dashboard` and `server`.

## Database write alarm

`sqld` can stop all writes while `/health` and reads continue to operate. Every 5 minutes, the `cron` service takes the write lock and releases it. If this is not successful, `cron` writes an `ERROR` line to its log.

To also get a message, set the optional variable `ALERT_WEBHOOK_URL` on the `cron` service to a Discord or Slack webhook URL. `cron` sends one message after three failures in a row, and one more when writes start again.

The alarm does not repair the database. To start writes again, restart `libsql`. The check writes no data, so it does not find a full volume.

To do a test of the webhook, open a shell with `railway ssh -s cron` and run this command. It sends the two messages and does not stop the database:

```bash
for i in 1 2 3; do DATABASE_URL=http://localhost:1 db-write-check; done; db-write-check
```

## Upgrading

All six OpenStatus services use commit `a363b69` of [openstatusHQ/openstatus](https://github.com/openstatusHQ/openstatus). The probe image has only a `latest` tag, thus `probe/Dockerfile` selects the matching build by its digest. `libsql/Dockerfile` is pinned to `d6c75af` to match upstream. All versions are in this repository, thus a new deploy of the template gets the same versions.

To upgrade OpenStatus:

1. Select a commit that has a tag in each of the six images: [`openstatus-dashboard`](https://github.com/openstatusHQ/openstatus/pkgs/container/openstatus-dashboard), `openstatus-status-page`, `openstatus-server`, `openstatus-workflows`, `openstatus-private-location` and `openstatus-db-migrate`. Upstream publishes images only for the services that a commit changes. To examine a tag, use `docker manifest inspect ghcr.io/openstatushq/<image>:<commit>`.
2. Change the tag in `db-migrate/Dockerfile`, push this change alone, and wait until `db-migrate` shows **Completed**.
3. Change the tag in `dashboard/Dockerfile`, `status-page/Dockerfile`, `server/Dockerfile`, `workflows/Dockerfile` and `private-location/Dockerfile`.
4. Change the digest in `probe/Dockerfile` to the digest of the probe image from the same week.
5. Set `OPENSTATUS_REF` in `tinybird-deploy/Dockerfile` to the full commit SHA.
6. If the new commit changes `packages/tinybird`, set the memory limit of `tinybird-local` to 2.5 GB and deploy that change. At 1.5 GB, a schema upgrade stopped with the error `Memory limit (total) exceeded`. A limit of 2.5 GB is the size that is known to work. It is not a measured minimum.
7. Push the changes. Railway rebuilds the applications, and `tinybird-deploy` loads the new analytics schema.
8. If you changed the memory limit, wait until `tinybird-deploy` shows **Completed**, then set the limit back to 1.5 GB.

Do step 2 before step 7, because the new application code uses the new database tables.

`tinybird-local/Dockerfile` changes files in the base Tinybird Local image, and the upstream `latest` tag changes frequently. Thus, the Dockerfile uses one known digest of the image. To use a newer Tinybird Local, change the digest in `tinybird-local/Dockerfile`.

The ClickHouse system logs in `tinybird-local` keep one day of data (previously one week or three months). When the TTL changes on an existing volume, ClickHouse renames the previous log tables to `*_0` (or `*_1`). To release that disk space immediately:

```bash
railway ssh -s tinybird-local -- clickhouse client -q "DROP TABLE IF EXISTS system.query_log_0, system.query_views_log_0, system.part_log_0, system.query_log_1, system.query_views_log_1, system.part_log_1"
```

## Rotate the Tinybird tokens

Generate a new pair and set them on the `tinybird-local` service (every consumer references those variables):

```bash
pip install tinybird
tb --output=json local generate-tokens
# set TB_LOCAL_WORKSPACE_TOKEN and TB_LOCAL_USER_TOKEN on tinybird-local, then redeploy tinybird-deploy
```

## Known limitations

- Only private locations work self-hosted. OpenStatus's public regions are cloud infrastructure and are not available.
- The dashboard's custom-domain form talks to Vercel; use `os-admin page-domain` instead.
- Status-page IP restriction trusts `X-Forwarded-For` and should not be relied on.
- API keys need Unkey; without it the REST API cannot authenticate.
- Status badges show "Unknown" until the pinned OpenStatus version contains [openstatusHQ/openstatus#3340](https://github.com/openstatusHQ/openstatus/pull/3340).
- Never expose `tinybird-local` or `libsql` publicly. They have no authentication beyond their tokens.

## Toolbox reference

```
os-admin workspaces | users | probes | pages
os-admin setup <workspace-id>
os-admin limits <workspace-id>
os-admin plan <workspace-id> [free|starter|team|scale]
os-admin register-probe <workspace-id>
os-admin assign-all <workspace-id>
os-admin page-domain <slug> <hostname>
os-admin page-icon <slug> <url>
os-admin sql "<statement>"
```

## For maintainers of this template

The whole project is defined in [`.railway/railway.ts`](.railway/railway.ts) (Railway Infrastructure as Code, CLI 5.42 or newer). To reproduce the reference project:

```bash
npm install
railway init --name openstatus
railway config plan
railway config apply
railway domain -s dashboard -p 3000
railway domain -s status-page -p 3000
railway domain -s server -p 3000
railway domain -s private-location -p 8080
```

Generate the template from the project (`railway templates create --project <id> --json`) and open the editor URL it prints. Railway drops literal values when it generates a template, so fill in these seven variables in the composer, then publish with `railway templates publish <id> --category Observability --readme-file README.md`:

| Service | Variable | Default to enter | Description to enter |
|---|---|---|---|
| `dashboard` | `PORT` | `3000` | The Next.js apps must listen on 3000; the other apps reference this value |
| `dashboard` | `AUTH_SECRET` | `${{secret(32)}}` | Auth.js secret, generated for you |
| `dashboard` | `RESEND_API_KEY` | `re_placeholder_not_configured` | Optional. Set a real Resend key to send notification emails; the magic link is printed in the dashboard logs either way |
| `workflows` | `CRON_SECRET` | `${{secret(32)}}` | Shared secret between the apps, the ingest server and the cron sidecar, generated for you |
| `probe` | `OPENSTATUS_KEY` | `${{secret(32)}}` | Private location token, generated for you; the regional probes derive theirs from it and `os-admin setup` registers all of them |
| `tinybird-local` | `TB_LOCAL_WORKSPACE_TOKEN` | the workspace token from `.railway/railway.ts` | Tinybird Local workspace token (must be a `tb local generate-tokens` token) |
| `tinybird-local` | `TB_LOCAL_USER_TOKEN` | the user token from `.railway/railway.ts` | Tinybird Local user token |

Every other variable is a `${{service.VAR}}` reference and survives generation. Make sure `status-page` has no `AUTH_URL` variable (only `dashboard` does); see `composer-values.md`. The template cannot pin a region per service, so after deploying, move `probe-us-west`, `probe-eu-west` and `probe-asia` to their regions (see First login below). `scripts/template-config.sh <code>` prints a template's stored configuration so you can check it. [`composer-values.md`](composer-values.md) has every block ready to paste. A template cannot keep Serverless or replica limits. The reference project gets them from `.railway/railway.ts`, and each person who deploys the template sets them with [Lower the bill](#lower-the-bill).

OpenStatus is AGPL-3.0 licensed; this repository only contains deployment configuration (MIT).
