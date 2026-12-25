# Agents

This repository has no build, no tests and no CI. Each service folder has a Dockerfile that adds settings to one pinned upstream image. `.railway/railway.ts` defines the Railway project.

Many agent sessions use this machine at the same time, and a full machine changes time and memory results. Do the smallest check that can show the fault.

## Checks

- For a change to Dockerfile text, run `docker build <folder>` for that folder only.
- For a change to a runtime setting, start one container of that service, with its limits from `.railway/railway.ts`.
- For a change to `.railway/railway.ts`, run `npm run plan`. If the plan shows more than your change, stop and tell the user.

## Local containers

- Run a maximum of two copies of a service at the same time: one baseline and one candidate.
- Give your containers, volumes, images and networks one name prefix. Remove all of them before you report.

## Limits

Each memory and CPU limit has a measured reason in the commit that set it. Before you measure a limit again, read `git log -p -- .railway/railway.ts`.