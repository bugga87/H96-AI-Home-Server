# H96 Max M9 field test report — 2026-12-25
[Русский](../ru/field-test-2026-12-25.md)

Status: partial functional acceptance of one device, based on operator console output. Raw private logs and secrets are excluded. This is neither a production image nor validation of all board revisions.

## Test configuration
- H96 Max M9, RK3576, target 4/64 GB; 3.82 GiB visible RAM, approximately 57 GiB root filesystem.
- Armbian v26.11 rolling, Debian trixie, kernel 7.3.5-edge-rockchip64; Docker 26.1.5+dfsg1.
- Ethernet end0; box Wi-Fi interface down; remote administration.
- TorrServer MatriX.152, Jackett (lscr.io/linuxserver/jackett:latest at test time), Xray. Jackett/Xray versions and image digests still need recording; mutable tags are not reproducible pins.

## Architecture
torrserver, jackett and h96-xray-test join both the default Docker bridge and an additional internal (--internal) network h96-media. Test subnets were 172.17.0.0/16 and 172.18.0.0/16; avoid overlaps when redeploying. Xray has the h96-vpn network alias on h96-media and exposes SOCKS5 on 10808 internally. Default external routes remain on the normal bridge. Do not publish SOCKS5 to the Internet; verify its local exposure and authentication separately.

Jackett: SOCKS5 (ProxyType=2, ProxyUrl=h96-vpn, ProxyPort=10808). TorrServer hybrid configuration:
```dotenv
TS_PROXYURL=socks5h://h96-vpn:10808
TS_PROXYMODE=tracker
HTTP_PROXY=socks5h://h96-vpn:10808
HTTPS_PROXY=socks5h://h96-vpn:10808
NO_PROXY=localhost,127.0.0.1,h96-vpn,192.168.0.0/16,172.17.0.0/16,172.18.0.0/16
```
NO_PROXY is generalized for publication; the field LAN used a /24. Adapt to the local LAN. HTTP(S) search and torrent-file retrieval are intended to use VPN; direct TCP peer and UDP tracker connections were observed. Not every metadata request path was independently packet-captured. Peers may see the home public IP. Media delivery to clients is local; ports 8090 and 9117 bind to the box LAN address, with no need for public forwarding.

Remote administration: separate key-only SSH service tested (password/root disabled for this sshd instance) and fallback reverse SSH tunnel through VPS. Both services active; UPnP timer checked the mapping. Public SSH is a private experiment, not the recommended default: prefer private-network or VPN access. Audit all listeners, restrictions and reboot recovery. The password restriction claim does not cover the separate original sshd instance.

## Functional checks
| Check | Result |
|---|---|
| Direct SSH and fallback tunnel | Active; direct login tested |
| Docker DNS, h96-vpn | Passed |
| External Docker DNS | NOERROR for api.ipify.org |
| Direct HTTPS and SOCKS5 from three container network namespaces | Different expected public IPs; both routes available |
| TorrServer /echo | MatriX.152 |
| Jackett HTTP | 301; service responds |
| Jackett Torznab, Sintel query, cache=false | 47 item elements; not validation of every indexer |
| Sintel range streaming | HTTP 206; requested ranges delivered |

Initial curl via nsenter -n failed DNS because host resolver settings (127.0.0.53) were retained. Explicit dig @127.0.0.11 in the network namespace and curl --resolve verified DNS and routing. Missing cat in the minimal Xray image is a missing utility, not a DNS failure.

## Media measurements
Legally available Sintel test film: https://webtorrent.io/torrents/sintel.torrent, video file index=6. Mean rate calculated from size_download/time_total or curl speed_download (1 Mbit/s = 10^6 bits/s).

| Mode | MiB | Total, s | First byte, s | Mbit/s |
|---|---:|---:|---:|---:|
| full (proxy; direct UDP also observed) | 4 | ~7.42 | — | 4.52 |
| tracker, first trial | 4 | 27.774 | — | 1.21 |
| tracker, repeat | 16 | 7.652 | 2.387 | 17.54 |
| tracker, revised cache and connection limit | 16 | 6.606 | 5.345 | 20.32 |

Last three byte ranges: 16777216–20971519, 67108864–83886079, 100663296–117440511. In full mode the .torrent was separately retrieved over SOCKS5 and uploaded. Conditions differed (peers, ranges, prefetch and possible cache effects). These are functional demonstrations, not controlled throughput comparisons or proof of a single parameter's effect. HTTP 206 does not establish sustained 4K playback. Approximately 106 Mbit/s after first byte in the final request may reflect buffered delivery, not sustained P2P throughput.

Final experimental TorrServer settings: CacheSize=536870912 (512 MiB), PreloadCache=25, ConnectionsLimit=50, DisableDHT=false, DownloadRateLimit=0. Previous values: 256 MiB, 50%, 25 connections. Nominal preload volume 128 MiB in both cases. Settings changed with container stopped and local backup retained.

Snapshot after final short test: TorrServer 47.3 MiB RAM, 6.62% CPU; system MemAvailable 3.2 GiB, swap 0 of 1.9 GiB, sensors 38.846–41.615 °C. Not peak or sustained load; longer memory and thermal testing required.

Repeat test example (replace H96_LAN_IP with the actual address):
```bash
curl -sS -G --noproxy '*' --max-time 180 \
  --range 100663296-117440511 \
  --data-urlencode 'link=https://webtorrent.io/torrents/sintel.torrent' \
  --data 'index=6' --data 'play=1' -o /dev/null \
  -w 'HTTP=%{http_code} bytes=%{size_download} Bps=%{speed_download} TTFB=%{time_starttransfer} total=%{time_total}\n' \
  "http://H96_LAN_IP:8090/stream/Sintel.mp4"
```

## Pending work
- Consolidated protected configuration backup proposed, execution not confirmed. Individual media configuration backups exist; verify recovery. Never run old and replacement containers simultaneously with shared writable bind mounts.
- Unified Docker Compose, version pinning, clean deployment test.
- Home gateway: Xray TProxy listens on TCP/UDP 12346; a narrow experimental chain targets a single client. TProxy and experimental gateway restart policies disabled; default FORWARD policy DROP. Box has no external IPv6 route; client IPv6 unverified. LAN DNS not configured. Do not change DHCP or global routing remotely. No virtual client was run; physical-client testing deferred until local access.
- Validate AirPlay, IPTV, sustained playback, headless reboot, DHCP reservation and service recovery. NPU/GPU, board revision compatibility and eMMC recovery remain unaccepted.

Public report intentionally excludes actual external IPs, keys, UUIDs, MAC addresses, tokens, API keys, complete VPN configurations and private backups.
