# AUTH-003 — alpha.39 manual authorization

## Live acceptance status

The operator reported all alpha.38.2 tests passed except update with preserved data. Earlier installation attempts failed due to environment variables entered as the container command, then a host port conflict; installation succeeded after correcting the settings. Keep the existing app and its native ixVolumes. This release adds manual OAuth usability; the update acceptance test is still open.

## Configure an authorized OAuth client

The manual flow uses Yandex's documented manual-token redirect (https://yandex.ru/dev/id/doc/ru/tokens/debug-token), not the separate automatic authorization-code/PKCE callback. Register your own OAuth client and ensure it has the provider-approved permissions required by the intended integration. In its registered Redirect URI list add https://oauth.yandex.ru/verification_code. A generic OAuth client does not guarantee access to the books service.

In TrueNAS Custom App > Edit > Environment Variables (not Command), set:

- BOOKFETCH_YANDEX_ENABLED = 1
- BOOKFETCH_OAUTH_CLIENT_ID = your registered client identifier

Set BOOKFETCH_OAUTH_CLIENT_SECRET only if needed for your own client and other configured authorization modes. Never share credentials or the final URL. Do not use the historical third-party client. The automatic callback still needs its own registered BOOKFETCH_OAUTH_CALLBACK_URL.

After publication and a backed-up update to alpha.39, open Settings > Yandex Books > Sign in by copying the address. The browser reserves a blank tab synchronously, removes its opener, then navigates only to the validated official authorization origin. If blocked or closed, the modal provides a direct link and copy fallback. Sign in, copy the complete final URL, return to the modal and paste it into the masked input. The existing session-bound, expiring, single-use state validation and exact redirect origin/path checks remain in force. The user-submitted final URL is not stored in logs or returned to the browser. The token is stored using the existing restricted token file. Use HTTPS or a trusted LAN.

The status API distinguishes disabled source and missing/invalid OAuth client without exposing credentials. CI tests the synthetic full API flow and actual browser handler logic with a simulated DOM, including blocked popup, invalid URL, stale attempt, network failure and clipboard fallback. No real provider credentials, live provider authorization or real browser interaction are tested by CI. The catalog template still uses alpha.37 until the new image is published and tested. No live NAS modification is made by this commit.

## Alpha.39.1 — explicit manual client configuration

At the operator's request the historical client identifier is accepted only when explicitly configured for the existing manual browser flow. It is not a default and is not embedded as an active client in any deployment configuration. Device-code and automatic callback authorization continue to reject the historical identifier. Use a client only if permitted by its owner and the provider; provider acceptance and access permissions are not established by this change. The existing official redirect, session/state validation, token validation and token storage are unchanged. Existing tokens are not replaced until successful completion. CI exercises only synthetic responses. No live authorization is performed by CI.

## Alpha.39.2 — provider-selected registered redirect

The operator reported OAuth error 400 (redirect_uri mismatch) on alpha.39.1. The original upstream src/auth.py uses the provider-selected registered redirect, not verification_code, for its historical client. When the operator is permitted to use that client and explicitly configures it, the manual flow now omits redirect_uri, allowing the provider to enforce its own registered default. The submitted result must use HTTPS and the exact client-specific Yandex OAuth origin, with a root path and no query, in addition to the existing state, session, expiry, token and single-use checks. The actual live default path and state return remain unverified; any unexpected address is rejected rather than broadening the allowlist. Custom clients retain the verification_code redirect. Device-code and automatic callback are unchanged. No live OAuth credentials or authorization requests are used in tests.

## Alpha.39.3 — observed callback path

The operator confirmed the provider returns the client-specific HTTPS origin with `/auth/finish?platform=ios` and an OAuth fragment containing state, access_token, token_type, expires_in and cid. The manual historical-client branch now accepts exactly that path and query, replacing the earlier unverified root-path assumption. Other paths, duplicate or additional query parameters, other origins and non-HTTPS URLs remain rejected. Session binding, state matching, expiry, token validation and single-use completion remain unchanged. The own-client flow is unchanged. The regression test uses invented token, state and client reference values only. A successful live token import and subsequent authorized API request still need operator verification. Never disclose a complete callback URL; revoke any exposed access token.
