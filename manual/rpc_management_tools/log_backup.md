# Log Backup

The robot PC (RPC) keeps its logs in `/root/.rby1/logs`. Attach these logs when you report a problem to the support team (see [Error Reporting](../sdk/troubleshooting/error_reporting.md)).

::: info Applies to
Model A, Model M and Model UB. The log retention rules are for robot software 0.11.x; 0.10.x deletes logs by age (see [Log retention](#log-retention)).
:::
<!-- OWNER-CHECK(Q21): confirm that this page documents robot software and Web UI 0.11.x. -->

## Download logs from the Web UI (recommended)

1. Open the Web UI and go to **Settings > Utilities**.
2. Under **Log Downloads**, press one of the buttons:
   - **Download Recent Logs**: only the 10 newest robot logs (`rby1-*.log`), without the fault logs. The file is usually smaller.
   - **Download All Logs**: every file in the log folder, including the fault logs (`fault-*.csv`).

Downloading all logs can take a few minutes. Start one log download at a time and wait until it has finished before you start another.

## Log retention {#log-retention}

The RPC deletes old logs automatically. After a fault, download the logs as soon as you can,
with **Download All Logs**: **Download Recent Logs** does not contain the fault log of a `MajorFault`.

From robot software 0.11.0, logs are deleted by size, not by age. The robot software checks the log folder when the RPC starts and every 10 minutes:

| Files | Limit | What is deleted when the limit is exceeded |
| --- | --- | --- |
| Fault logs (`fault-*.csv`, one file for each `MajorFault`) | 1 GB (1024 MB) for all fault logs together | The oldest fault logs. |
| The whole log folder (robot logs, fault logs and other files) | 2 GB (2048 MB) | The oldest robot logs (`*.log`). Fault logs are not deleted in this step. These robot logs are kept: the newest one, each one that names a fault log still on the RPC, and the one just before it. |

The robot software starts a new robot log file when the current file reaches 100 MB, and at local midnight.
How long a log stays on the RPC depends on how fast new logs are written.

::: info Differences in 0.10.x
Up to robot software 0.10.x, logs are deleted only when the RPC starts. Then robot logs and fault logs older than 7 days are deleted,
and only the 20 newest robot logs and the 20 newest fault logs are kept.
:::

## Copy logs with the log_backup tool

Use the `log_backup` tool when the Web UI is not available. You run it on the user PC (UPC) or on another Linux PC that can reach the RPC over SSH.

### Download

- log_backup (for the UPC): <a href="https://rainbowco-my.sharepoint.com/:u:/g/personal/rby_support_rainbow-robotics_com/ERiwb3eeqsdKmtmBNwQhRL4BiY0Ww_saFcCZfqvs0OpNaQ?e=knc3bm" target="_blank" rel="noopener noreferrer">Download</a>

### Usage

::: tip Accept the RPC host key first
The tool logs in with `ssh` but cannot answer the host key question. On a PC that has never connected to this RPC, the login fails. Connect once by hand before you run the tool:

```bash
ssh root@<RPC IP address>
# Answer "yes" to the host key question. Then press Ctrl+C at the password prompt.
```

If `ssh` reports `REMOTE HOST IDENTIFICATION HAS CHANGED` (for example after the RPC software was reinstalled), remove the old key with `ssh-keygen -R <RPC IP address>` and connect once again.
The source code and the released binary were not compared, so this step is based on the source code.
:::

```bash
# The tool uses sshpass for the SSH login
sudo apt-get install -y sshpass

# Make the tool executable (once)
chmod +x log_backup

# Run the tool
./log_backup <RPC IP address>

# Example (UPC, wired connection to the RPC)
./log_backup 192.168.30.1
```

The tool compresses the log folder on the RPC and copies it to `logs.tar.gz` in the current directory.

::: warning
The tool always writes to `logs.tar.gz` and overwrites an existing file with that name. Rename or move an earlier backup before you run the tool again.
:::

If the tool prints `Error compressing logs.` or `Error downloading logs.`, check that `sshpass` is installed, that the RPC address is correct, that the RPC host key was accepted (see [Usage](#usage)), and that the RPC is reachable (for example with `ping`).

Verified against: robot core v0.11.0 and dev `rby1-web/cleanup_logs.sh` (size limits, kept files), `rby1-web/update.sh` (cleanup at boot and every 10 minutes), `core/base/logger.h` and `core/base/size_daily_file_sink.h` (new file at 100 MB and at midnight), `rby1-web/rby1-backend/rby1_web/operator/routers/system.py` (`download_logs`, `download_recent_logs`), `rby1-web/rby1-frontend/src/components/SettingComponents/Utilities.vue` (**Log Downloads** buttons); robot core v0.10.0 to v0.10.7 `rby1-web/cleanup_logs.sh` and `rby1-web/update.sh` (7 days, 20 files, at boot only), `rby1-web/rby1-backend/main.py` (`download_logs`, `download_recent_logs`), `rby1-web/rby1-frontend/src/components/SettingComponents/Utilities.vue` (**Log Downloads** buttons).
