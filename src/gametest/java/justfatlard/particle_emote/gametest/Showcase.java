package justfatlard.particle_emote.gametest;

import justfatlard.pandorical.api.PandoricalApi;
import justfatlard.pandorical.gametest.Pictures;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.client.CameraType;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;

/**
 * The pictures for the readme and the mod page: the grid of twelve as V opens it, and a player
 * seen from the front in the middle of the hearts they have just thrown.
 */
public final class Showcase implements FabricClientGameTest {
	private static final long SEED = 20261218L;

	@Override
	public void runTest(ClientGameTestContext context) {
		// Only a picture comes of this, so without -Ppictures its world is not built at all.
		if (!Pictures.wanted()) return;
		try (TestSingleplayerContext world = Pictures.world(context, SEED)) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			connection.waitForChunksRender();
			// The grid is a Pandorical screen, sent once the client has said hello.
			server.waitFor(s -> PandoricalApi.isAvailable(connection.getServerPlayer()));
			Pictures.stage(context, server, Pictures.MORNING);
			// A player, not a spectator: an emote is thrown off somebody standing there.
			server.runCommand("gamemode creative @a");

			Vec3 stand = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				BlockPos at = Pictures.dryGround(s.overworld(), spawn.getX(), spawn.getZ(), 24);
				if (at == null) throw new AssertionError("no dry ground near spawn");
				Pictures.clearAround(s.overworld(), at, 6, 6);
				return Vec3.atBottomCenterOf(at);
			});
			// Facing out over the land, so the grid has the world behind it.
			server.runCommand("tp @a %.2f %.2f %.2f 200 8".formatted(stand.x, stand.y, stand.z));
			Pictures.settle(context, connection);

			as(server, connection, "emote");
			context.waitFor(client -> client.gui.screen() != null);
			context.waitTicks(10);
			Pictures.shootScreen(context, connection, "menu");
			context.runOnClient(client -> client.gui.setScreen(null));
			context.waitTicks(10);

			// Seen from the front, the way everybody nearby sees it.
			server.runCommand("tp @a %.2f %.2f %.2f 200 -4".formatted(stand.x, stand.y, stand.z));
			context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_FRONT));
			try {
				Pictures.settle(context, connection);
				as(server, connection, "emote love");
				// A few frames as the hearts rise and spread, to choose the one that shows both. The
				// last, once they have, is the readme's love; the rest stay in the run folder.
				int waited = 0;
				for (int at : new int[] {6, 12, 18, 26}) {
					context.waitTicks(at - waited);
					waited = at;
					if (at == 26) {
						keep(context.takeScreenshot(TestScreenshotOptions.of("love")
							.withSize(Pictures.WIDTH, Pictures.HEIGHT).disableCounterPrefix()), "love");
					} else {
						context.takeScreenshot(TestScreenshotOptions.of("love-" + at)
							.withSize(Pictures.WIDTH, Pictures.HEIGHT).disableCounterPrefix());
					}
				}
			} finally {
				context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
			}
		}
	}

	/** A command as the player, as typing it would. */
	private static void as(TestServerContext server, TestServerConnection connection, String command) {
		server.runOnServer(s -> s.getCommands().performPrefixedCommand(
			connection.getServerPlayer().createCommandSourceStack(), command));
	}

	/** Into the mod's screenshots/ folder, as Pictures keeps its own; the test runs in build/run/clientGameTest. */
	private static void keep(Path shot, String name) {
		Path folder = Path.of("").toAbsolutePath().getParent().getParent().getParent().resolve("screenshots");
		try {
			Files.createDirectories(folder);
			Files.copy(shot, folder.resolve(name + ".png"), StandardCopyOption.REPLACE_EXISTING);
		} catch (IOException e) {
			throw new AssertionError("could not keep the picture " + name + " in " + folder, e);
		}
	}
}
