# Webiost Capacity Planner

Offline Python tools for hosting decisions. How much headroom does one application need? How much storage do separate client accounts need together?

The distinction matters. Adding disk usage across days counts the same files repeatedly. Taking the largest of several client accounts ignores every other client. The two commands below use different CSV layouts to prevent that mix-up.

Use Python 3.9 or newer. There are no dependencies, network calls, sign-ins or uploads. Download the files and run the commands from the project directory. Keep real usage exports out of public repositories. The examples below use invented measurements.

## Budget for a WordPress migration

Use the [migration worksheet](wordpress-migration.md) to separate live site storage, preview copies and mail. Run `python migration.py migration-example.csv --growth 20` to check the worked example.

## Did the new host get faster or did slow visits disappear?

Take five measurements before a move and five after. Keep the URL, network, device, cache state and test window comparable. Record **every first attempt**, including failures. Put retries and warm visits in separate series. Do not paste browser logs, cookies, account names or URLs into a shared CSV.

```sh
python reliability.py load-example.csv
```

The fictional [sample data](load-example.csv) illustrates a misleading improvement.

| Series | Successful page loads | Median TTFB of successful loads | Failed attempts |
| --- | ---: | ---: | --- |
| Before | 5 of 5 | 440 ms | None |
| After | 3 of 5 | 320 ms | One reset and one QUIC error |

The median fell by 27.3%, yet two visitors out of five in this example never received a usable page. Keep the old host available while investigating. Five attempts illustrate the calculation. They cannot establish a provider's uptime.

For a browser cross-check, use the [three-reading TTFB comparison](https://webiost.com/blog/hosting-performance-before-you-move/#speed-comparison) with 420, 460, 440 and 340, 310, 320. This reproduces the two medians. The CSV adds the missing failure counts. Keep the full sample when making a decision.

In a local copy, name each series and record the outcome as `ok`, `reset`, `quic`, `timeout`, `http_error` or `other`. For a successful page use the elapsed time in milliseconds from navigation start to the first response byte. Leave the last column empty on failure. A failed visit is never a zero millisecond load. A series with no successes has no median. Do not mix first-byte times with page render times.

## Size one application

```sh
python planner.py single samples.csv --extra 25
```

The example represents three observations of the **same** workload. Enter CPU in cores used. For example, 60% of an allocation of four cores is 2.4 cores. Use consistent GB units across all samples. Include the operating system and any backups kept on that volume.

```csv
cores,ram_gb,disk_gb
2.4,4,40
0.9,6.3,34
1.7,5,37
```

Expected output is **3 vCPU, 8 GB RAM, 50 GB storage**. Each peak is multiplied by 1.25 and rounded up independently. A single unusual spike can dominate the result. Compare a typical week with a release or trading peak before making a decision.

For a visual check, enter 2.4, 6.3 and 40 in [Webiost’s VPS sizing calculator](https://webiost.com/vps-hosting#vps-sizing) with 25% extra capacity. Try 50% and see which constraint changes first. Neither method measures disk latency, network throughput, CPU generation or the impact of shared resources.

## Plan separate client accounts

```sh
python planner.py accounts clients.csv --extra 25
```

Use one row per **distinct account**. The included example contains 5, 9.5 and 3 GB. The minimum is three accounts and 22 GB of pooled storage after rounding up. For providers that reserve each account's full quota, enter the quotas instead of current usage.

Compare both limits separately. A package with 30 GB and two accounts fails the account test even though it has enough disk. For an example of how fixed plan fees affect margins, use [Webiost’s reseller cost calculator](https://webiost.com/super-reseller-hosting/#reseller-profit). Enter a conservative per-client allocation when clients differ. Check bandwidth and mailbox limits separately.

## Validate the estimate

1. Compare peak and typical samples. Investigate any difference caused by a runaway job or a one-off export.
2. Rehearse with representative traffic on a staging system. Record response times, memory pressure, disk wait and application errors.
3. For a remote desktop workload, repeat the test with the expected number of simultaneous sessions. Confirm application and user licensing separately. [Webiost’s Windows session checklist](https://webiost.com/windows-rdp-vps#pricing) shows what to specify in a quote request.
4. Repeat the calculation with the revised figures. Keep the raw data and decision notes private.

Run `python -m unittest -v` for the calculation tests. Use `--extra 0` to report unbuffered values rounded up to whole units. Invalid input returns exit code 2.

Published by Webiost. The linked calculators and service examples are our own. Estimates are for planning only and do not create an order.
