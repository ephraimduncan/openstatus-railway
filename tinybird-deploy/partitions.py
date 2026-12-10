"""Prepare OpenStatus Tinybird files before `tb deploy`.

1. Partition short-TTL data sources (< 32 days) by day or week so Tinybird's
   partition-vs-TTL check passes on both fresh installs and schema backfills.
2. Add a FORWARD_QUERY on raw data sources adding `attempts` when upgrading a
   live workspace from before #3029 (including tcp_response__v0's jsonpath fix).
3. Drop `DEPLOYMENT_METHOD alter` from materialized pipes so multi-commit
   upgrades that also migrate upstream data sources deploy in one step.
"""

import json
import os
import re
import urllib.request
from pathlib import Path

PARTITION = re.compile(r'^ENGINE_PARTITION_KEY "(.*)"$', re.MULTILINE)
TTL_DAYS = re.compile(r'^ENGINE_TTL ".* \+ toIntervalDay\((\d+)\)"$', re.MULTILINE)
ALTER_METHOD = re.compile(r'^DEPLOYMENT_METHOD alter\n?', re.MULTILINE)


def main():
    url = f"{os.environ['TB_HOST']}/v0/datasources?token={os.environ['TB_TOKEN']}"
    with urllib.request.urlopen(url, timeout=60) as response:
        datasources = json.load(response)["datasources"]
    live = {
        source["name"]: source["engine"].get("engine_partition_key")
        for source in datasources
    }
    columns = {
        source["name"]: [col["name"] for col in source.get("columns", [])]
        for source in datasources
    }

    for path in sorted(Path("datasources").glob("*.datasource")):
        text = path.read_text()
        changed = False
        partition = PARTITION.search(text)
        if partition:
            short = new_key(partition.group(1), text)
            key = short or live.get(path.stem)
            if key and key != partition.group(1):
                text = text[: partition.start(1)] + key + text[partition.end(1) :]
                print(f"{path}: partition by {key}")
                changed = True
        if (
            not path.stem.startswith("mv__")
            and path.stem in columns
            and "`attempts`" in text
            and "attempts" not in columns[path.stem]
            and "FORWARD_QUERY" not in text
        ):
            cols = ", ".join(columns[path.stem])
            text = f"{text.rstrip()}\n\nFORWARD_QUERY >\n    SELECT {cols}, toInt16(1) AS attempts\n"
            print(f"{path}: added FORWARD_QUERY for attempts migration")
            changed = True
        if changed:
            path.write_text(text)

    for folder in ("materializations", "pipes"):
        for path in sorted(Path(folder).glob("*.pipe")):
            text = path.read_text()
            updated, count = ALTER_METHOD.subn("", text)
            if count:
                path.write_text(updated)
                print(f"{path}: removed DEPLOYMENT_METHOD alter")


def new_key(key, text):
    ttl = TTL_DAYS.search(text)
    if not (ttl and key.startswith("toYYYYMM(") and int(ttl.group(1)) < 32):
        return None
    column = key[len("toYYYYMM(") : -1]
    return f"{'toDate' if int(ttl.group(1)) < 7 else 'toMonday'}({column})"


main()
