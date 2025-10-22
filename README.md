# antp_mpy
An asynchronous NTP client module for Micropython.

## How to Install
```
mpremote mip install github:m24h/antp_mpy
```

## Usage and Examples

```python
# network should be connected before
import asyncio, antp
asyncio.run(antp.sync_rtc('64.62.194.188', 28800))
asyncio.run(antp.ntp_time('64.62.194.188', 28800))
```