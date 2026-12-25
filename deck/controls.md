# What every button of the Steam Deck does

The game reads an ordinary gamepad by itself (`game/scripts/gamepad.gd`): sticks, triggers and buttons go through **unchanged**. Only the trackpads and the four grips need something from Steam's layout.

## For Steam's layout (the box helper reads this part)

| Part of the Deck | What Steam should send | Why |
|---|---|---|
| Both sticks, both triggers (analog), A B X Y, LB RB, L3 R3, D-pad, View, Menu | the same thing of an ordinary gamepad (XInput) | the game knows them all |
| Right trackpad | **mouse** (moving it moves the pointer, a light haptic is welcome) | beside the pad, at any time |
| Right trackpad, click | **left mouse button** | takes, places, presses |
| Left trackpad | **the left stick of the gamepad** (joystick) | moves the view, like the left stick |
| Left trackpad, click | key **F6** | the same as L4 |
| L4 (upper left grip) | key **F6** | held: look down from above |
| L5 (lower left grip) | key **F7** | back to the castle |
| R4 (upper right grip) | key **F8** | turn the tower in the hand |
| R5 (lower right grip) | key **F9** | fly to the enemy: next gate by day, next group by night |
| Touch screen | nothing special: it acts as the mouse | a tap is a click. With a tower in the hand the first tap shows how it would stand there, a second tap on the same place builds it |
| Gyro | off | |

F6 to F9 mean nothing else in the game, and it counts them as part of the pad: the signs on the screen stay with the pad's letters. None of the four can cost anything if a hand squeezes it by accident. Please send the keys as a plain press (down while held, up when let go), without repeat ("turbo").

The game must be **started without any word behind `--`** on the Deck: words there mean "a test", and then nothing is kept and no match is written.

## By day

| Button | What it does |
|---|---|
| Left stick | moves the view |
| Right stick | moves the pointer. Let go, it settles on the hexagon or the button under it |
| Right trackpad, touch screen | the mouse |
| RT / LT | closer / further away |
| LB / RB | the tower or workplace before / after, through every open tier. Only those you can pay for today |
| D-pad left / right | a tower chosen that can be made better: the left or the right card of its next step. Else the page of towers before / after: his own of a tier, the shared ones of that tier, then the next tier. LB and RB go on from there |
| D-pad up / down | raise / lower the land: takes the tool in the hand, A does it |
| A | takes, places, chooses, presses |
| B | puts away what is in the hand, closes the panel, back |
| X, something in the hand | turns it by one side (held: goes on turning) |
| X, a building chosen | **held**: undo (built today) or take down. The house of an ally: takes it in the hand to move it, once a day |
| X, while a refusal says "X: 220 gold" | opens the trader at the row of what is missing, whatever is in the hand |
| X, neither | the pointer goes to the castle's orders, one after the other: raise the castle, hire, trader, skills, the sheet of all towers. A gives the order, B goes back |
| Y, a tower chosen | shows its two cards; if nothing can be bought, says why |
| Y, no tower chosen | **held**: sounds the horn and ends the day (A held with the pointer on the horn does the same) |
| L3 (press the left stick) | flies to the next enemy gate. Held: back to the castle |
| R3 (hold the right stick down) and move it | turns and tilts the view. Twice quickly: the usual view |
| Menu (right, three lines) | pause |
| View (left, two squares) | help: what the buttons do |

## By night

| Button | What it does |
|---|---|
| A on a tower, then left / right | makes it better with the gold that has come in, no worker needed. Nothing else can be built or changed by night |
| RB / LB | the night runs faster / slower (1, 2, 3 times), also the next one. After "At the gate!" either of them gives the chosen speed back |
| L3 | flies to the enemies nearest to the castle, then to the next group. Held: back to the castle |
| all others | as by day |

## Windows (title, pause, trader, help, the end)

| Button | What it does |
|---|---|
| Left stick, D-pad | from button to button |
| A | presses it; after the trackpad, what the trackpad points at |
| B or Menu | closes the window, where there is a way back |
| Y, on the title | gets a newer version, if the title says that there is one; again: stops |

## New land in the morning

| Button | What it does |
|---|---|
| Left stick or D-pad left / right | from card to card |
| A | **held**: adds the chosen land |
| LB / RB | turns it |
| X | mirrors it |
| D-pad up / down | the other gate, if there are two |
| Y | look around first: left stick moves, right stick turns and tilts, RT / LT closer and further; Y, A or B goes back |
| B | puts the card back |
| Menu | pause |

The Deck shakes shortly when a tower is placed and when the castle is struck. The pause menu can switch that off.
