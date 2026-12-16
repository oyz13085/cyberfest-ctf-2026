# After Hours (FOR-03)

**Category:** Forensics
**Difficulty:** Medium
**Author:** Ooi
**Tester:**

## Description (shown on CTFd)

> Someone broke into the Cyberfest registration server last night, between 2 and 3 AM. Our organiser was asleep. Find out how they got in and what they did.

## Files given

- `dist/after_hours.zip` (about 150 KB), containing `access.log` and `auth.log`

## Hints

1. Start with the time window. Who was busy on the website between 2 and 3 AM?
2. The attacker didn't guess the password. Where could they have found it?
3. Some of what the attacker typed isn't plain text.

## Concept taught

Log analysis: filtering by time, spotting a web scan, pivoting on an IP between two logs, reading SSH and sudo log lines, recognising persistence (a backdoor account), and decoding base64.
