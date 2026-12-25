Hex Defense on the Steam Deck
=============================

Installing (once)
1. On the Deck: Steam button > Power > Switch to Desktop.
2. Open Konsole, type or paste this line, Enter. No password is needed.
   curl -L https://github.com/munkeemann/hex-defense/releases/latest/download/update.sh | bash
3. Go back to Gaming Mode. Hex Defense is in the library, under Non-Steam.

A new version
The title of the game says when there is one: press Y, it is fetched (about 120 MB) and the game starts again as the new
version, in Gaming Mode. Your valley, your settings and your matches stay.
The other way, should the game not start: in Desktop Mode, application menu > Games > Update Hex Defense.

Your matches
The game writes down how each match went. They stay on the Deck. Only if you once got the game from a PC with serve.py
(the way to try a build that is not on GitHub) and it runs there, they go there by themselves whenever you start
or close the game. On the PC, python tools/match.py --deck shows the last one.

Good to know
- The buttons: press View (the two squares) in the game.
- The grips or trackpads do nothing? Restart Steam once. Or: press the controller icon on the game's page, then
  Templates: "Hex Defense".
- The pictures appear after going back to Gaming Mode. A picture you chose yourself stays.
- If it does not start, the log is in Home > .local/share/godot/app_userdata/Hex Defense > logs.
- To take it off the Deck: remove it from the library, then delete Home > Games > HexDefense
  and, in Home > .local/share/applications, the two files hex-defense....desktop.
