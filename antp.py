_delta=__import__('time').gmtime(0)[0]
if _delta==2000:
    _delta=3155673600
elif _delta==1970:
    _delta=2208988800
else:
    del _delta
    raise NotImplementedError('Unsupported time system')

# host must be in 'x.x.x.x' dot-number format
# `host` must be in 'x.x.x.x' dot-number format
# `zone` is the seconds of time zone adjustment
# `timeout` is the second of timeout setting
# OSError(110) will be raised if timeout, other exceptions may be raised if failed
# return an 8-tuple (year, month, mday, hour, minute, second, weekday, yearday) like time.gmtime() does
async def ntp_time(host, zone=0, timeout=10):
    from time import gmtime
    from asyncio import sleep_ms
    import socket
    client=socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.bind(('0.0.0.0',0))
    client.settimeout(0)
    req=b'\x1B'+bytes(47)
    host=(host, 123)
    timeout=max(1, timeout*1000)
    while timeout>0:
        try:
            timeout-=300 # maybe client.sendto() throws exception, so process timeout first 
            client.sendto(req, host)
            # sleep() is the best way for UDP transmission that does not require high response speed
            await sleep_ms(300)
            msg=client.recv(48)
            if len(msg)>=44:
                val=(msg[40]<<24)+(msg[41]<<16)+(msg[42]<<8)+msg[43]-_delta
                if val>0: 
                    return gmtime(val+zone)
        except OSError:
            pass
    raise OSError(110) # ETIMEOUT

# this will set retrieved NTP time to RTC
# `host` must be in 'x.x.x.x' dot-number format
# `zone` is the seconds of time zone adjustment
# `timeout` is the second of timeout setting
# OSError(110) will be raised if timeout, other exceptions may be raised if failed
async def sync_rtc(host, zone=0, timeout=5):
    tm=await ntp_time(host, zone=zone, timeout=timeout)
    __import__('machine').RTC().datetime((tm[0], tm[1], tm[2], tm[6] + 1, tm[3], tm[4], tm[5], 0))
