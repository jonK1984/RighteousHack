# RighteousHack agent testing: lessons learned

Every coding agent must read this before testing and follow every rule. REPORT any problem with the automated test harness itself (driving RighteousHack in a real terminal/PTY in the sandbox: hangs, timeouts, stuck prompts, startup or tty snags) that is NOT already listed here, with its cause and fix, so it can be added. Real game-code bugs you find and fix are not harness problems. Do not silently retry around new harness problems.

## Game mechanics (renamed in RighteousHack)
- Wizard mode is prophet mode. All #wiz commands start with #pro (#prolevelport, #prowish, #progenesis, #promap, #proidentify).
- Anointing oils replace many potions; use #anoint. Quaff is for elixirs.
- Scrolls are verses, read with #read or r.
- Spellbooks are prophecy books; prophecies use #meditate.

## PTY / automated play tests (Nov 28, 2026)
1. Wrap every PTY test in `timeout 20` to `timeout 30`, and kill NetHack with SIGKILL in a `finally:` block. NetHack ignores SIGTERM in tty mode; never `proc.terminate(); proc.wait()`. (This caused ~10-minute hangs and wasted credits.)
2. Use `pty.fork()` and set the terminal size to 24x80 with TIOCSWINSZ immediately. `pty.openpty()` defaults to 0x0, and `start_new_session=True` without TIOCSCTTY gives "gettty: Inappropriate ioctl for device".
3. Use a clean nethackrc: do NOT set `symset:ASCII` (invalid; causes a fatal "Hit return to continue" pause). Include `!tutorial`.
4. Delete stale lock/save files (`nethackdir/*<name>*`, `nethackdir/save/*<name>*`) or answer 'y' to "Old game in progress".
5. Clear the title screen ([press enter]) and the 2-page intro --More-- before sending commands.
6. In --More-- / [yn] helpers, check only the latest output chunk, never the cumulative transcript, or it loops forever.
7. Check #ride success with "Ride" on the status line or "You mount", not "mount" (the prophet prompt says "Force the mount to succeed?").
8. #anoint with object detection shows a scripture --More-- before drawing objects; clear it first.
9. Kni-strt is noteleport: #prolevelport by number from there fails ("A mysterious force prevents you from taking the broad way."). Use #prolevelport -> ? -> another quest level (e.g. Kni-loca) first; numbers inside The Quest are relative dlevels.
10. Farlook in PTY tests: in farlook, `.` describes a square and EXITS farlook, `;` describes without exiting, `m` does not cycle monsters (`M` jumps to the next visible monster). An amulet of ESP shows distant monsters only while also wearing a blindfold. Fix: wish for and put on (P) both an amulet of ESP and a blindfold, dismiss the one-time farlook Tip, then use `M;` inside farlook.
11. Wand of death is the "rod of final judgement" in RighteousHack; wishing for it in prophet mode gives an unidentified rod (e.g. "a runed rod") until identified.
12. Ctrl+T (#proteleport) shows "Where do you want to be teleported?--More--": send a space before moving the cursor. Inside getpos(), `>` selects (like `.`); it does not jump to the down stairs.
13. Command-line `-g male` is rejected ("Expected MAXPLAYERS"); set role and gender in the temp nethackrc (OPTIONS=role:Knight,gender:male,...). Prophet mode (-D) always names the hero Elisha regardless of -u.

## Static checks
- Run all `test/*_checks.py`; each should finish in seconds. Wrap long runs in `timeout`.
- Windows MSVC nmake cannot be built on the Linux VM; say so, don't attempt it.
