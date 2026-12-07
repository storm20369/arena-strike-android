Arena Strike - APK project
1) Actions tab -> "Build APK" runs on every push (2-6 min).
2) Open the finished run -> Artifacts -> arena-strike-apk -> unzip -> app-release.apk
   (or grab the signed APK from Releases: v1.3)
3) On the phone: allow "install unknown apps" and open the APK.
Every release is signed with the same keystore (as-release.jks, password in
.github/workflows/build.yml), so new versions install over the old one.

What is new in v1.3
- New main menu: player card with level bar, coins and gems, gold play button,
  achievements / leaderboard / daily missions on the side, and shop, upgrade,
  settings, help and exit along the bottom.
- In-game HUD: health bar, round timer, ammo counter, radar, joystick and
  fire / jump / reload buttons, plus a pause button.
- Shop with category tabs (weapons, armor, gear), upgrade screen with stat bars,
  settings with volume, graphics and language, help screen, daily missions,
  achievements and a local leaderboard.
- Player names: you type a name before playing. It is saved on the phone, can be
  changed from the menu, and shows above your character, in the HUD and above
  every other player in the room.
- Round timer: reach the kill target before the time runs out.

Online rooms (v1.2 onwards)
- One player types a room name and taps "إنشاء روم". A room code appears in a
  small badge at the top centre of the screen.
- The other player types that code and taps "انضمام".
- Connection is direct phone-to-phone (WebRTC) through PeerJS's free public
  broker; no account, no card. STUN only.
- If the connection fails, the game shows a message instead of freezing.

Needs internet for three.js (CDN on first launch) and for online rooms.
Bots mode works offline after the first launch.
