# Melune Android preview

These cumulative patches use the two original 2.5.1 source parts at commit 768ae325. The archive on main is unchanged. To prepare any milestone from the repository root, run the following with a fresh directory.

    bash updates/prepare.sh 2.5.2 /tmp/melune-252
    cd /tmp/melune-252/Melune-main
    bash gradlew :core:testDebugUnitTest --tests '*StreamRecoveryTest' :app:assembleRelease -PuniversalOnly=true -PrequireTdlib=false

Use 2.6.0, 2.7.0 or 3.0.0 with a different directory to include later stages. Melune.zip in each output contains its complete source. The existing release workflow needs the original two parts replaced with the new split archive to publish a milestone. Never publish a debug-signed APK. Retire patches when rebasing the source parts.

## Release checks

- 2.5.2 (61). Check Songs in Search, Library and the player. Keep account, destructive sync, external link and attribution text accurate. Under Sound and quality, test Slow connection on both networks. Automatic recovery responds to Media3 stream depletion, not initial startup. Test at 96 kbps, interrupt for 15 seconds, then restore. Confirm new uncached audio requests prefer approximately 64 kbps for 10 minutes after rebuffering and return to the selected setting later. Already resolved URLs and existing playback may keep their quality. Compare stalls per 30 minutes with 2.5.1. Test seek, local files and airplane mode. A five-second resume target can increase the wait after a stall.
- 2.6.0 (62). Have a consenting friend share a Circle profile. Confirm the mix uses only matching top-three artist names and your own history. Hide the card when no match exists or the profile is private. No history upload or compatibility percentage.
- 2.7.0 (63). Check calendar-day streaks across midnight and daylight saving boundaries. Try a Replay period containing saved and unsaved songs in airplane mode. The downloaded selection includes verified files from up to 25 top songs. With Slow connection or temporary recovery active, saved copies take precedence over online playback.
- 3.0.0 (64). After ten seconds of a catalog track, open Share and Show QR code. Scan on a second phone. Verify the track and timestamp. The link opens in the receiving app and does not transfer a queue or stop the first device.

Test upgrades with a backed-up profile and the existing signing identity before any OTA publication. 4.1.0 was released from its signed release branch.

- 3.0.1 (65). Open Spaces offline and confirm a visible room. Test cold start, pause and resume during launch, switch themes, sit, move and reload a saved layout. If the initial renderer stalls, the screen automatically starts the compatibility renderer after four seconds of visible loading. The preview workflow now builds 3.0.1.

- 3.1.0 (66). Preview target. Test Orbit expanded and compact, narrow widths, pause, seek, silent audio and reduced motion. Verify sustained vocals and instruments as well as drums. The meter follows recent RMS and spectral energy, without source separation. Check Circle > Privacy > Back up Circle on Android 9+ with a screen lock and client-side encrypted backup enabled. This is optional. Verify a completed backup on a test profile, then restore the same signed build. Confirm accepted contacts, blocks, name and prior history, with sharing off and old invitations disabled. Confirm no account sessions or pending invitations return. Negative checks include backup off, encryption unavailable and missing entries. Do not uninstall a live profile to test. The latest Android snapshot can lag and quota, settings, transport and signing identity affect availability.

- 4.0.0 (67) · Prism. Use the equalizer icon beside the Home profile during playback or expand Orbit. Enable Music-reactive effects in Aura. Test 12-band placement, layered instruments, silence, skip and seek, both compact and expanded Orbit, the optional overlay, and the reduced-motion and battery modes. Prism uses frequencies and transients from decoded audio, with no microphone or stem separation. Check the cleaner Home, Library and song menu. Profile hosts Circle, Replay and Spaces. Existing saved data and legacy routes are preserved. Run the core PrismTest before release.

- 4.1.0 (68). Verify the one-time update summary, scrolling sound presets, immersive Prism, party ribbons and compact progress line. Test Home artist variety after recent listens with known genres. Test Circle on two consenting test identities. Private is the default. Choose a permanent username and copy its full identity suffix. After explicitly turning private mode off, check exact lookup and request approval on the second device, then return to private and check rejection of name requests. Listings use signed, addressable public relay events with a requested seven-day expiry. Relays can retain past names and searches. No global bare-name reservation is implied. Sharing the playing song with approved friends is separate and off by default.

- 4.1.1 (69). Preview. Test the host and guest on separate Android devices. Switch the guest from Wi-Fi to cellular, then leave it disconnected across a track transition. On reconnect verify host time, queue tail and membership. Repeat with the host offline, including a host buffering stall. The host remains authoritative. Explicit leave, removal and process death are separate from a network interruption. Check Home from Library, nested pages and Search in both layouts. Only plays and likes should feed the picks.
