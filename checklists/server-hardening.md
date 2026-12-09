# Server hardening checklist

Verifies the [environment standard](../docs/01-environment-standard.md) on a
Linux host running Docker. Complete it when the server is built, after
platform changes and at least yearly. It is a baseline drawn from the CIS
Controls and the CIS Benchmarks for Linux and Docker, not a full benchmark
assessment. For that, run a CIS benchmark assessment tool against the host.

Commands are for Ubuntu Server LTS. Adapt them for other distributions.

## Accounts and remote access

- [ ] HRD-01 Each administrator has an individual account with `sudo`. No shared accounts. (ENV-05)
- [ ] HRD-02 SSH: `PermitRootLogin no`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`. *Verify: `sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|kbdinteractiveauthentication'`*
- [ ] HRD-03 SSH is restricted by source address or reachable only through a VPN where practical, and repeated failures are throttled (for example with fail2ban).
- [ ] HRD-04 The hosting provider account, DNS and registrar accounts have MFA and more than one named administrator. (ENV-02)

## System

- [ ] HRD-05 The OS release is supported. *Verify: `lsb_release -a` against the vendor's lifecycle page.* (ENV-11)
- [ ] HRD-06 Automatic security updates are enabled. *Verify: `systemctl status unattended-upgrades` and `/etc/apt/apt.conf.d/20auto-upgrades`.*
- [ ] HRD-07 A reboot policy exists for kernel updates. *Verify: `/var/run/reboot-required` is not weeks old.*
- [ ] HRD-08 Time is synchronized. *Verify: `timedatectl`.* Log timestamps are useless otherwise.
- [ ] HRD-09 No unneeded services listen on the network. *Verify: `sudo ss -tulpn`.*
- [ ] HRD-10 Disk usage is monitored with an alert threshold. Docker logs are size-limited (`max-size`, `max-file`).

## Network

- [ ] HRD-11 Host firewall default-deny inbound, allowing 22 (restricted), 80 and 443. (ENV-10)
- [ ] HRD-12 The provider's network firewall, if available, applies the same rules as a second layer.
- [ ] HRD-13 **External verification (recommended):** from another network, `nmap -Pn -p- <server address>` shows only the intended ports. Docker publishes ports by writing its own packet filter rules, which can bypass a host firewall such as ufw. A rule that looks closed locally may be open. (ENV-08, ENV-10)
- [ ] HRD-14 No database port (5432, 3306, 1433, 27017, 6379) and no management panel port answers from the internet.
- [ ] HRD-15 The management panel is reachable only through VPN, private network or an identity-aware proxy, with MFA. (ENV-08)

## Docker

- [ ] HRD-16 Docker Engine is a supported version, installed from the official repository.
- [ ] HRD-17 Only administrators are in the `docker` group. Membership is equivalent to root. *Verify: `getent group docker`.*
- [ ] HRD-18 The Docker API is not exposed over TCP. *Verify: `sudo ss -tlpn | grep -E '2375|2376'` returns nothing.*
- [ ] HRD-19 No application container mounts `/var/run/docker.sock`. *Verify: `docker ps -q | xargs docker inspect --format '{{.Name}} {{range .Mounts}}{{.Source}} {{end}}' | grep docker.sock`.* The reverse proxy and the panel may need it; those are documented exceptions. (ENV-12)
- [ ] HRD-20 No container runs privileged or with host networking. *Verify: `docker ps -q | xargs docker inspect --format '{{.Name}} privileged={{.HostConfig.Privileged}} net={{.HostConfig.NetworkMode}}'`.*
- [ ] HRD-21 Application containers run as non-root. *Verify: `docker ps -q | xargs docker inspect --format '{{.Name}} user={{.Config.User}}'`; empty means root.*
- [ ] HRD-22 Application containers have memory and CPU limits, `no-new-privileges`, and dropped capabilities.
- [ ] HRD-23 Each application has its own Docker network. Databases are attached only to their application's network and publish no ports.
- [ ] HRD-24 Images come from the company registry or official images, on supported tags. Unused images and stopped containers are pruned.

## TLS

- [ ] HRD-25 Certificates are issued and renewed automatically, and expiry is monitored. (ENV-09)
- [ ] HRD-26 HTTP redirects to HTTPS. HSTS is sent. TLS 1.0 and 1.1 are disabled.

## Backups and recovery

- [ ] HRD-27 Database dumps and uploaded files are backed up daily, encrypted before leaving the server. (ENV-31)
- [ ] HRD-28 One copy is stored with a different provider or account than the server, with credentials that allow writing new backups but not deleting old ones.
- [ ] HRD-29 Retention is defined (for example 7 daily, 4 weekly, 12 monthly).
- [ ] HRD-30 The decryption key is stored outside the server, and at least two people can reach it.
- [ ] HRD-31 Recommended: a restore into a clean environment was tested in the last quarter. Date and duration: __________
- [ ] HRD-32 The platform configuration itself (panel settings, proxy configuration, compose files) can be rebuilt from documentation or a backup.

## Logging and monitoring

- [ ] HRD-33 Container logs are collected and retained per ENV-29 where a Tier 3 application is hosted.
- [ ] HRD-34 SSH sign-ins and `sudo` use are logged and retained.
- [ ] HRD-35 Uptime, certificate, disk and backup alerts reach a person, and a test alert has been received. (ENV-30)

## Result

Date: __________  Performed by: __________  Exceptions recorded: __________
