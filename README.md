# Particle Emote

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/particle-emote"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

A menu of particles to throw off yourself. Press **V**, pick one, and everybody nearby sees it.

![A player standing on a grassy hillside with a burst of red hearts rising off their head](screenshots/love.jpg)

## What this mod does

Multiplayer has chat for what you mean and no way at all to say it without stopping to type. Say "yes" across a build site, cheer somebody's redstone, or be visibly cross about a creeper, without taking your hand off the mouse.

## The twelve

| | | | |
|---|---|---|---|
| **Love** hearts | **Yes** green sparkle | **No** angry puff | **Music** notes |
| **Party** totem confetti | **Magic** enchanting glyphs | **Spark** electric | **Boom** explosion |
| **Fire** flames | **Smoke** smoke | **Snow** snowflakes | **Poof** cloud |

Chosen for what they read as rather than for what they are. Nobody thinks "angry villager particle", they think the other player is cross with them, and everything in the list had to be legible at a distance, over a shoulder, with no text beside it.

**Every button wears the particle it throws.** Not a drawn approximation of it: the icons are the game's own particle textures, so the heart on the button is the heart you throw, and an emote whose particle Mojang restyles restyles with it. The name is in the tooltip, for the ones where a grey cloud needs saying out loud.

## Using it

**Press V.** The grid opens, you press one, it closes, the burst happens. One keystroke in and one click out, because an emote you have to think about is an emote nobody sends.

![The emote grid: twelve buttons in three rows, each showing its own particle, a heart, a green sparkle, an angry puff, a music note, a totem star, an enchanting glyph, an electric spark, an explosion, a flame, smoke, a snowflake and a cloud](screenshots/menu.jpg)

The key is rebindable in the normal controls screen, under Pandorical, where it shows up as "Emote menu". It is bound to V on first join and your own change sticks after that.

**Or type it.** `/emote` opens the same grid. `/emote love` skips it and goes straight to the burst, with the twelve names as tab completions, which is the form to put in a command block or a macro.

**Or keep your own.** The twelve are also offered once as a Pandorical action menu called "Emotes", which is yours to put on a key of your choosing and trim down to the four you actually use. Its buttons run the same `/emote` command and wear the same pictures.

## How a burst behaves

**It lasts a second**, thrown a little at a time over twenty ticks rather than all at once. A single puff is over before anyone looks up; a second of it is something a person standing nearby actually sees happen.

**It follows you.** The particles are aimed at wherever you are each tick, so emoting and then walking off trails the burst behind you, which is most of the fun of it.

**One at a time.** Emoting again replaces the burst you were already running rather than stacking on it, so leaning on the key cannot turn one player into a fountain the server has to send to everybody in render distance.

## For server owners

### Pandorical

Server-side, with [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical) beside it. There are no items, no blocks, no recipes and no art: the grid is a Pandorical screen described to the client, and every particle is one the game already knows how to draw.

Pandorical is required on the server; the mod will not load without it, because the grid and the keybind are both Pandorical's.

**A client without Pandorical sees other people's emotes perfectly** (they are ordinary particles), but has no menu and no key of its own. `/emote love` still works from chat, so the mod is usable from a vanilla client, just not comfortably.

### Development

Installing, the icons and adding an emote are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
