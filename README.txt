Arena Strike - APK project
1) Actions tab -> "Build APK" runs on every push (2-6 min).
2) Open the finished run -> Artifacts -> arena-strike-apk -> unzip -> app-release.apk
   (or grab the signed APK from Releases: v1.2)
3) On the phone: allow "install unknown apps" and open the APK.
Every release is signed with the same keystore (as-release.jks, password in
.github/workflows/build.yml), so new versions install over the old one.

Online rooms (v1.2)
- One player types a room name and taps "إنشاء روم". A room code appears in a
  small badge at the top centre of the screen.
- The other player types that code and taps "انضمام".
- Connection is direct phone-to-phone (WebRTC) through PeerJS's free public
  broker; no account, no card. TURN relay (openrelay.metered.ca) is used when
  the two networks can't connect directly.
- If the connection fails, the game shows a message instead of freezing.

Needs internet for three.js (CDN on first launch) and for online rooms.
Bots mode works offline after the first launch.
