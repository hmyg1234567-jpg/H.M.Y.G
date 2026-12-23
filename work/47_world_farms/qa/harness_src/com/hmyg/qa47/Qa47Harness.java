package com.hmyg.qa47;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Optional;

import net.minecraft.block.Block;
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

@Mod("hmyg_qa47")
public class Qa47Harness {
    private static final Logger LOG = LogManager.getLogger("QA47");
    private static final String NS = "hmyg_world_farms";

    public Qa47Harness() {
        MinecraftForge.EVENT_BUS.register(this);
    }

    private void report(String check, boolean pass, Object value) {
        LOG.info("QA47|{}|{}|{}", check, pass ? "PASS" : "FAIL", value);
    }

    private void checkRegistryItem(String path) {
        try {
            Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation(NS, path));
            boolean ok = item != null && item.getRegistryName() != null
                    && (NS + ":" + path).equals(item.getRegistryName().toString());
            report("item_" + path, ok, item == null ? "null" : item.getClass().getName());
        } catch (Throwable t) {
            LOG.error("QA47_STACK_item_" + path, t);
            report("item_" + path, false, "EX:" + t);
        }
    }

    private void checkRecipe(MinecraftServer server, String path) {
        try {
            RecipeManager rm = server.func_199529_aN();
            Optional opt = rm.func_215367_a(new ResourceLocation(NS, path));
            String val = opt.isPresent()
                    ? "present output=" + ((IRecipe) opt.get()).func_77571_b().func_77973_b().getRegistryName()
                    : "MISSING";
            report("recipe_" + path, opt.isPresent(), val);
        } catch (Throwable t) {
            LOG.error("QA47_STACK_recipe_" + path, t);
            report("recipe_" + path, false, "EX:" + t);
        }
    }

    @SubscribeEvent
    public void onServerStarting(FMLServerStartingEvent event) {
        MinecraftServer server = event.getServer();
        String[] items = {"capsule_iron_farm", "capsule_xp_farm", "capsule_sugarcane_farm",
                "capsule_forest_farm", "capsule_wheat", "capsule_redstone", "farm_collector"};
        for (String p : items) checkRegistryItem(p);
        try {
            int count = 0;
            for (ResourceLocation k : ForgeRegistries.ITEMS.getKeys()) {
                if (NS.equals(k.func_110624_b())) count++;
            }
            report("namespace_item_count", count == 7, count);
        } catch (Throwable t) {
            LOG.error("QA47_STACK_ns_items", t);
            report("namespace_item_count", false, "EX:" + t);
        }
        try {
            Block b = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(NS, "farm_collector"));
            int bcount = 0;
            for (ResourceLocation k : ForgeRegistries.BLOCKS.getKeys()) {
                if (NS.equals(k.func_110624_b())) bcount++;
            }
            boolean ok = b != null && bcount == 1 && b.getRegistryName() != null
                    && "hmyg_world_farms:farm_collector".equals(b.getRegistryName().toString());
            report("block_farm_collector", ok, "block=" + (b == null ? "null" : b.getClass().getName()) + " nsBlocks=" + bcount);
        } catch (Throwable t) {
            LOG.error("QA47_STACK_block", t);
            report("block_farm_collector", false, "EX:" + t);
        }
        checkRecipe(server, "capsule_wheat");
        checkRecipe(server, "capsule_redstone");
        checkRecipe(server, "farm_collector");
        // SavedData: fresh world -> instance exists, dragonDefeated == false
        try {
            Class<?> sd = Class.forName("com.hmyg.farms.common.DragonFarmsSavedData");
            Method getter = null;
            for (Method mm : sd.getDeclaredMethods()) {
                if (mm.getName().equals("get") && mm.getParameterCount() == 1
                        && mm.getParameterTypes()[0] == MinecraftServer.class) getter = mm;
            }
            Object data = getter.invoke(null, server);
            boolean defeated = true;
            if (data != null) {
                Field f = sd.getDeclaredField("dragonDefeated");
                f.setAccessible(true);
                defeated = f.getBoolean(data);
            }
            report("saveddata_dragon_flag_fresh", data != null && !defeated,
                    "instance=" + (data != null) + " dragonDefeated=" + defeated);
        } catch (Throwable t) {
            LOG.error("QA47_STACK_saveddata", t);
            report("saveddata_dragon_flag_fresh", false, "EX:" + t);
        }
        // Creative tab + expansion fields via reflection
        try {
            Class<?> mainMod = Class.forName("com.hmyg.farms.HmygWorldFarmsMod");
            Field tabF = mainMod.getDeclaredField("TAB");
            tabF.setAccessible(true);
            Object tab = tabF.get(null);
            Class<?> exp = Class.forName("com.hmyg.farms.WorldFarmsV2Expansion");
            Field fcF = exp.getDeclaredField("FARM_COLLECTOR");
            fcF.setAccessible(true);
            Object fc = fcF.get(null);
            report("tab_and_expansion_block", tab != null && fc != null,
                    "TAB=" + (tab == null ? "null" : tab.getClass().getName())
                            + " FARM_COLLECTOR=" + (fc == null ? "null" : fc.getClass().getName()));
        } catch (Throwable t) {
            LOG.error("QA47_STACK_tab", t);
            report("tab_and_expansion_block", false, "EX:" + t);
        }
        // Command /hmygfarms registered?
        try {
            Object commands = server.func_195571_aL();
            Object dispatcher = commands.getClass().getMethod("func_197054_a").invoke(commands);
            Object root = dispatcher.getClass().getMethod("getRoot").invoke(dispatcher);
            Object child = root.getClass().getMethod("getChild", String.class).invoke(root, "hmygfarms");
            report("command_hmygfarms_registered", child != null, "child=" + (child != null ? child.getClass().getSimpleName() : "null"));
        } catch (Throwable t) {
            LOG.error("QA47_STACK_command", t);
            report("command_hmygfarms_registered", false, "EX:" + t);
        }
        LOG.info("QA47|HARNESS_DONE|END");
    }
}
