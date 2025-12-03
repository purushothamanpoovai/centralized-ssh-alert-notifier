# Client Alert Writer

## Purpose
This script runs on the client server to send alerts to the central monitoring system.
You use it inside cron jobs, backup tasks, ETL workflows, or any automated process that needs to send simple status messages.
The script writes alert data into a local JSON file in /tmp. The central monitoring server reads these alerts.

## Basic Usage

Send a simple alert:
python3 alert_notifier.py ":db_team" "Archival process" status failed database portal table users

Send an alert and fail the job:
python3 alert_notifier.py ":db_team" "Archival Failed" status fail job daily_job && exit 1

## Arguments Format
```python
python3 alert_notifier.py "<tags>" "<title>" key1 value1 key2 value2 ...
```
tags  = routing info (example: :db_team)
title = short title
key/value pairs = detailed fields

## Tags Format
type:target_chat:message_id

```
type:
  sheet       -> send to Google Sheets
  attachment  -> send attachments
  empty       -> normal text
```
target_chat:
  chat or group name as configured on the central server

message_id (optional):
  used to update the same message
```
Examples:
db_team
sheet:DailyReport:Prod
attachment:tech_support
```
## Key-Value Data Format
Use key/value pairs:
key1 value1 key2 value2 key3 value3 ...

```
Keys can include flags:
|base64     -> send long data safely
|code-bash  -> send log/code blocks
|md         -> send as markdown

```
Example:
python3 alert_notifier.py ":db_team" "WSREP error" database portal node node01 "log|code-bash|base64" "$(grep WSREP /var/log/mysql/error.log | base64 -w0)"

## Sending Attachments

Single attachment:
```python
python3 alert_notifier.py "attachment:testing" "Sleep Report" "sleep.txt" "$(base64 -w0 /tmp/sleep_report.txt)"
```

Multiple attachments:
```python
python3 alert_notifier.py "attachment:tech_support" "Output Files" "log.txt" "$(base64 -w0 /tmp/log.txt)" "slow.txt" "$(base64 -w0 /tmp/slow_queries.txt)"
```
## Sending Data to Google Sheets
```
python3 alert_notifier.py "sheet:DailyArchival:Prod" "Archival Summary" A "$(date)" C switch D "$table" E "$partition" F "$count"
```

## Storage Location
All alerts are written to:
 /tmp/.monitor_alerts.json

File locking is used to avoid corruption.

## Notes
The client script ONLY writes alerts.
Forwarding to Telegram, WhatsApp, Sheets, or Webhooks is done by the central server.

