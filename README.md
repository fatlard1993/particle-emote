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

## Using it

**Press V.** The grid opens, you press one, it closes, the burst happens. `/emote` opens the same grid, and `/emote love` skips it and goes straight to the burst. A burst lasts a second, and follows you.

![The emote grid: twelve buttons in three rows, each showing its own particle, a heart, a green sparkle, an angry puff, a music note, a totem star, an enchanting glyph, an electric spark, an explosion, a flame, smoke, a snowflake and a cloud](screenshots/menu.jpg)

## Learn more

- [The twelve](docs/the-twelve.md): the emotes, why these twelve, and the particle each button wears.
- [Using it, and how a burst behaves](docs/using-it.md): the key, `/emote`, the Emotes action menu, and how long a burst lasts, how it follows you, and why it does not stack.

## For server owners

### Pandorical

Server-side, with [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical) beside it. There are no items, no blocks, no recipes and no art: the grid is a Pandorical screen described to the client, and every particle is one the game already knows how to draw.

Pandorical is required on the server; the mod will not load without it, because the grid and the keybind are both Pandorical's.

**A client without Pandorical sees other people's emotes perfectly** (they are ordinary particles), but has no menu and no key of its own. `/emote love` still works from chat, so the mod is usable from a vanilla client, just not comfortably.

### Development

Installing, the icons and adding an emote are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
