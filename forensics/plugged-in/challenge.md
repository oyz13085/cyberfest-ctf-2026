# Plugged In (FOR-02)

**Category:** Forensics
**Difficulty:** Medium
**Author:** Ooi
**Tester:**

## Description (shown on CTFd)

> During setup, someone plugged a mystery USB device into the registration desk laptop. Our USB capture caught everything that happened next. What did they type?

## Files given

- `dist/plugged_in.zip` (contains `capture.pcap`, a USB capture)

## Hints

1. Two USB devices are talking in this capture. Which one is the keyboard?
2. Every key press is just a number. Someone must have written down which number is which key... (search: USB HID usage table)
3. Did they make any typos? Keyboards have a key for fixing those.

## Concept taught

USB HID keyboard reports: filtering a USB capture by device, reading 8-byte keyboard reports (modifier byte for Shift, key code byte), mapping key codes with the HID usage table, and replaying Backspace.
