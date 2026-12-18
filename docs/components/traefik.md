# Traefik (built-in reverse proxy)

The stack bundles a Traefik reverse proxy that terminates TLS for the dashboard
and the server:

- Automatic Let's Encrypt certificates over **TLS-ALPN** (the `websecure`
  entrypoint sets `allowACMEByPass`); ACME state lives in the
  `traefik_letsencrypt` volume.
- `web` (80) redirects to `websecure` (443).
- Routers: `netbird-dashboard` (`Host(<domain>)`), `netbird-grpc` (h2c backend),
  and `netbird-backend` (relay / WebSocket / API / OAuth2). gRPC timeouts are
  disabled for long-lived streams.
- It owns `172.30.0.10` in the `netbird` bridge network
  (see [networking.md](networking.md)) and is trusted as the reverse proxy in
  both `reverseProxy.trustedHTTPProxies` and `reverseProxy.trustedPeers`.
- Its entrypoints set `aliasHeadersStrategy=delete` for `web` and `websecure`,
  preventing spoofed header aliases while keeping legitimate headers intact.

The image is pinned by `traefik_version` (Renovate-tracked). External reverse
proxies are supported through `server.trusted_peers` (an extra trusted proxy address per
entry).
