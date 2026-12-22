# Analytics

Use production logs to investigate Guide traffic, broken links, and server issues.

## Use cases

- **Find missing redirects.** Rank Heroku router 404s by path, excluding query strings and obvious bot probes. Check Gunicorn referrers for broken links. When an old Guide URL has a clear replacement, add a Wagtail redirect and verify that the old URL leads to a working page.
- **Investigate server issues.** Group router 5xx responses by hour and path to see whether failures affect one endpoint or several parts of the site. Check router `service` times for slow responses, then look at Django errors and Heroku platform logs around the same UTC timestamps for clues about the cause.
- **Analyze traffic patterns.** Use router logs to compare origin request volume and status rates by time, path, or locale. Gunicorn logs add referrers and user agents. Use Cloudflare data for requests served at the edge.

## Retrieve older logs

`swo logs get` queries the live index, which retains about two weeks of logs for this project. SolarWinds makes hourly archives available for up to a year, subject to what the account has archived. To download individual hours in the dashboard, open **Settings → Logs → Log Archives**. [SolarWinds log archiving](https://documentation.solarwinds.com/en/success_center/observability/content/settings/log-archive.htm).

For the December 2026 export we used `GET /v1/logs/archives` with the same `SWO_API_URL` and `SWO_API_TOKEN` used by `swo`. Set `START_TIME` and `END_TIME` to the desired UTC boundaries in `YYYY-MM-DDTHH:MM:SSZ` format, both within the past year. The following Bash example lists and downloads one page with `curl` and `jq`. [CLI setup](development/hosting-environment.md#application-logs) · [SolarWinds API reference](https://api.na-01.cloud.solarwinds.com/v1#/logs/listLogArchives).

```bash
set -euo pipefail
umask 077
mkdir -p archives

page=$(curl --fail --silent --show-error --get "$SWO_API_URL/v1/logs/archives" \
  --header "Authorization: Bearer $SWO_API_TOKEN" \
  --data-urlencode "startTime=$START_TIME" \
  --data-urlencode "endTime=$END_TIME" \
  --data-urlencode 'pageSize=1000')

jq -r '.logArchives[] | [.name, .downloadUrl, .archiveSize] | @tsv' <<< "$page" |
  while IFS=$'\t' read -r name url bytes; do
    file="archives/$name"
    if [[ -f "$file" && $(wc -c < "$file") -eq $bytes ]]; then
      continue
    fi
    curl --fail --silent --show-error --location --retry 3 \
      --output "$file.part" "$url"
    if [[ $(wc -c < "$file.part") -ne $bytes ]]; then
      printf 'Size mismatch for %s\n' "$name" >&2
      exit 1
    fi
    mv "$file.part" "$file"
  done

jq -r '.pageInfo.nextPage // empty' <<< "$page"
```

For a bulk export, list the range in monthly windows and follow each `pageInfo.nextPage` URL with an authenticated request to the regional API until it is empty. If the result is a relative path, prepend `SWO_API_URL`. Download each page promptly and list it again if the signed S3 URLs expire. The S3 requests use those signed URLs alone. Start with an empty destination for each account and reuse it on retries. Compare the downloaded filenames with the requested UTC hours to record gaps.

Each `YYYY-MM-DD-HH.json.gz` file contains newline-delimited JSON for the entire SolarWinds organization for that UTC hour. Filter the `host.name` field to `wagtail-guide-production` for Guide. For origin traffic and 404 counts, use `syslog_appname = 'heroku/router'` with `heroku.path` and `heroku.status`. Gunicorn access logs have `syslog_appname = 'app'` and an `apache` object with fields for referrer and user agent. Django messages in `logmsg` are useful when investigating application errors. Requests served directly by Cloudflare require Cloudflare traffic data.

Keep the downloads and API responses in private local storage. The archive can include request data, IP addresses and ingestion metadata, and the listing response contains signed URLs.
