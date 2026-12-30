# Commander life counter

A life counter for Magic: The Gathering Commander games. One phone in the middle of the table, 2 to 6 players, each panel turned to face its seat.

It's a single `index.html` with no build step. Besides its tab icon, the only thing it loads is a Google Font, and it falls back to a system font offline.

## Use it

Open the [live version](https://morgpo.github.io/commander-life-counter/), or download `index.html` and open it in a browser.

- **Life:** tap the left half of a panel to lose 1, the right half to gain 1. Hold for 10 at a time.
- **Damage:** tracks commander damage per opponent, plus poison. Commander damage comes off life automatically.
- **Out:** 0 life, 21 damage from one commander, or 10 poison.
- **Undo:** covers life, damage, poison and New game. Quick repeat taps undo as one step.
- **Setup:** player count, starting life (20, 25, 30 or 40), names and panel rotation.

The screen stays on while the counter is open, in browsers that support it. On iPhone and iPad, tap a panel once after opening to start it. The current game is saved in the browser's local storage, so a reload keeps it. Undo history is not saved.

## Known gap

Partner commanders share one damage count per player. The rules track each commander separately.

## Tests

```sh
pip install -r requirements-dev.txt
playwright install chromium
pytest
```

If you already have Chromium, set `CHROMIUM_PATH` to use it.

## License

The code is under the [MIT License](LICENSE).

Commander life counter is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC. See the [Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy).
