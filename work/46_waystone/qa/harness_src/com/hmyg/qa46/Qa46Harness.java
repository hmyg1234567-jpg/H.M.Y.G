package com.hmyg.qa46;

import java.lang.reflect.Field;
import java.util.List;
import java.util.Optional;

import net.minecraft.item.Item;
import net.minecraft.item.crafting.IRecipe;
import net.minecraft.item.crafting.RecipeManager;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.server.FMLServerStartingEvent;
import net.minecraftforge.registries.ForgeRegistries;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

@Mod("hmyg_qa46")
public class Qa46Harness {
    private static final Logger LOG = LogManager.getLogger("QA46");
    private static final String NS = "hmyg_waystone_pad";

    public Qa46Harness() {
        MinecraftForge.EVENT_BUS.register(this);
    }

    private void report(String check, boolean pass, Object value) {
        LOG.info("QA46|{}|{}|{}", check, pass ? "PASS" : "FAIL", value);
    }

    private void checkItem(String check, String path, String expectedClass) {
        try {
            Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation(NS, path));
            boolean ok = item != null && item.getClass().getName().contains(expectedClass);
            report(check, ok, item == null ? "null" : item.getClass().getName());
        } catch (Throwable t) {
            LOG.error("QA46_STACK_" + check, t);
            report(check, false, "EX:" + t);
        }
    }

    private void checkRecipe(MinecraftServer server, String check, String path) {
        try {
            RecipeManager rm = server.func_199529_aN();
            Optional opt = rm.func_215367_a(new ResourceLocation(NS, path));
            String val;
            if (opt.isPresent()) {
                Item out = ((IRecipe) opt.get()).func_77571_b().func_77973_b();
                val = "present output=" + out.getRegistryName();
            } else {
                val = "MISSING";
            }
            report(check, opt.isPresent(), val);
        } catch (Throwable t) {
            report(check, false, "EX:" + t);
        }
    }

    @SubscribeEvent
    public void onServerStarting(FMLServerStartingEvent event) {
        MinecraftServer server = event.getServer();
        // 1-3: items registered with expected classes
        checkItem("item_waystone_kit", "waystone_kit", "WaystoneKitItem");
        checkItem("item_warp_tablet", "warp_tablet", "WarpTabletItem");
        checkItem("item_recall_scroll", "recall_scroll", "RecallScrollItem");
        // 4: exactly 3 items in mod namespace
        try {
            int count = 0;
            for (ResourceLocation k : ForgeRegistries.ITEMS.getKeys()) {
                if (NS.equals(k.func_110624_b())) count++;
            }
            report("mod_namespace_item_count", count == 3, count);
        } catch (Throwable t) {
            report("mod_namespace_item_count", false, "EX:" + t);
        }
        // 5-7: recipes loaded by datapack
        checkRecipe(server, "recipe_waystone_kit", "waystone_kit");
        checkRecipe(server, "recipe_warp_tablet", "warp_tablet");
        checkRecipe(server, "recipe_recall_scroll", "recall_scroll");
        // 8: total recipe collection size (sanity that datapack loaded)
        try {
            RecipeManager rm = server.func_199529_aN();
            report("total_recipes_loaded", rm.func_199510_b().size() > 100, rm.func_199510_b().size());
        } catch (Throwable t) {
            report("total_recipes_loaded", false, "EX:" + t);
        }
        // 9: obelisk vanilla blocks resolvable (kit blk() must not NPE)
        String[] blocks = {"minecraft:chiseled_stone_bricks", "minecraft:polished_blackstone_bricks",
                "minecraft:sea_lantern", "minecraft:lodestone"};
        boolean allOk = true;
        StringBuilder sb = new StringBuilder();
        for (String b : blocks) {
            Object v = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(b));
            if (v == null) allOk = false;
            sb.append(b).append("=").append(v != null).append(" ");
        }
        report("obelisk_blocks_resolvable", allOk, sb.toString().trim());
        // 10-11: static state via reflection on the real mod class
        try {
            Class<?> mod = Class.forName("com.hmyg.waystone.WaystoneForgeMod");
            Field listF = mod.getDeclaredField("GLOBAL_WAYSTONES"); listF.setAccessible(true);
            List<?> list = (List<?>) listF.get(null);
            report("global_waystones_empty_at_boot", list != null && list.isEmpty(), "size=" + (list == null ? -1 : list.size()));
            Field chF = mod.getDeclaredField("CHANNEL"); chF.setAccessible(true);
            Object ch = chF.get(null);
            report("channel_nonnull", ch != null, ch == null ? "null" : ch.getClass().getName());
        } catch (Throwable t) {
            LOG.error("QA46_STACK_reflect", t);
            report("global_waystones_empty_at_boot", false, "EX:" + t);
            report("channel_nonnull", false, "EX:" + t);
        }
        LOG.info("QA46|HARNESS_DONE|END");
    }
}
