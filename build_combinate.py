import os
import json
import random
import shutil
import zipfile
import threading
import subprocess
import urllib.parse
import urllib.request
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# 1. ГЕНЕРАЦИЯ АВАТАРКИ (ЧЁРНЫЙ КВАДРАТ, БЕЛЫЙ КРУГ, ЧЁРНАЯ БУКВА "C")
# ==============================================================================
def create_app_icon(ico_path="icon.ico", png_path="icon.png"):
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([8, 8, size - 8, size - 8], radius=48, fill="#101218", outline="#262A36", width=4)
    margin = 46
    draw.ellipse([margin, margin, size - margin, size - margin], fill="#FFFFFF")

    try:
        font = ImageFont.truetype("arialbd.ttf", 132)
    except Exception:
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", 132)
        except Exception:
            font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), "C", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = (size - th) // 2 - bbox[1] - 4
    draw.text((tx, ty), "C", fill="#101218", font=font)

    img.save(png_path, format="PNG")
    img.save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
    return ico_path

# ==============================================================================
# 2. ГЕНЕРАЦИЯ ВСЕХ ТЕКСТУР КОСМЕТИКИ (ШАПКИ, ПЕТЫ В т.ч. ДВЕРЬ, СПИНА)
# ==============================================================================
def generate_cosmetic_textures(tex_dir):
    os.makedirs(tex_dir, exist_ok=True)

    # 1. Пушистая чёрно-розовая шапка-ушанка (kishlak_hat.png)
    hat = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    hp = hat.load()
    for y in range(32):
        for x in range(64):
            is_pink = (18 <= x < 36 and y < 16) or (36 <= x < 52 and y >= 16)
            base = (242, 167, 190) if is_pink else (22, 22, 26)
            fluff = (-10 if (x + y) % 2 == 0 else 8)
            hp[x, y] = (
                max(0, min(255, base[0] + fluff)),
                max(0, min(255, base[1] + fluff)),
                max(0, min(255, base[2] + fluff)),
                255
            )
    hat.save(os.path.join(tex_dir, "kishlak_hat.png"))

    # 2. Нимб / Рожки (halo_horns.png)
    hh = Image.new("RGBA", (32, 32), (230, 162, 181, 255))
    hhd = ImageDraw.Draw(hh)
    hhd.rectangle([0, 16, 32, 32], fill=(24, 24, 30, 255))
    hh.save(os.path.join(tex_dir, "halo_horns.png"))

    # 3. Пет: Белая разбитая дверь из Pulse Visuals (pet_door.png)
    door = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dd = ImageDraw.Draw(door)
    dd.rectangle([2, 2, 18, 30], fill=(244, 246, 250, 255), outline=(190, 196, 208, 255))
    # Окошки верхней части двери и трещины
    dd.rectangle([5, 5, 9, 11], fill=(20, 24, 32, 255))
    dd.rectangle([11, 5, 15, 11], fill=(20, 24, 32, 255))
    # Разбитый угол и сколы
    dd.polygon([(12, 18), (19, 14), (19, 25), (14, 22)], fill=(0, 0, 0, 0))
    dd.line([(6, 15), (13, 19), (9, 25)], fill=(120, 128, 142, 255), width=1)
    dd.rectangle([4, 15, 6, 17], fill=(160, 168, 182, 255)) # Ручка
    door.save(os.path.join(tex_dir, "pet_door.png"))

    # 4. Пет: Призрак (pet_ghost.png)
    ghost = Image.new("RGBA", (32, 32), (242, 244, 248, 255))
    gd = ImageDraw.Draw(ghost)
    gd.rectangle([6, 4, 12, 14], fill=(18, 20, 26, 255))
    gd.rectangle([3, 7, 8, 11], fill=(18, 20, 26, 255))
    ghost.save(os.path.join(tex_dir, "pet_ghost.png"))

    # 5. Пет: Неоновый куб (pet_cube.png)
    cube = Image.new("RGBA", (32, 32), (26, 26, 34, 255))
    cd_cube = ImageDraw.Draw(cube)
    cd_cube.rectangle([2, 2, 29, 29], outline=(230, 162, 181, 255), width=2)
    cd_cube.rectangle([8, 8, 23, 23], fill=(184, 162, 230, 255))
    cube.save(os.path.join(tex_dir, "pet_cube.png"))

    # 6. Тёмные щупальца с фиолетовым отливом (tentacles.png)
    tent = Image.new("RGBA", (32, 32), (28, 30, 36, 255))
    td = ImageDraw.Draw(tent)
    for x in range(0, 32, 4):
        td.rectangle([x, 0, x + 1, 32], fill=(45, 48, 56, 255))
    td.rectangle([0, 22, 32, 32], fill=(115, 88, 165, 255))
    tent.save(os.path.join(tex_dir, "tentacles.png"))

    # 7. Чёрно-розовый плащ 50/50 (cape.png)
    cape = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cape)
    cd.rectangle([0, 0, 6, 17], fill=(24, 24, 29, 255))
    cd.rectangle([6, 0, 12, 17], fill=(230, 162, 181, 255))
    cd.rectangle([0, 15, 12, 17], fill=(184, 162, 230, 255))
    cape.save(os.path.join(tex_dir, "cape.png"))

    # 8. 3D-крылья (wings.png)
    wings = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wings)
    for y_off in (0, 16):
        wd.polygon(
            [(1, y_off + 2), (12, y_off + 1), (11, y_off + 9), (6, y_off + 14), (1, y_off + 11)],
            fill=(24, 24, 29, 245),
            outline=(230, 162, 181, 255)
        )
    wings.save(os.path.join(tex_dir, "wings.png"))

# ==============================================================================
# 3. ИСХОДНЫЙ КОД МОДА (JAVA 21 / FABRIC 1.21.11)
# ==============================================================================
JAVA_FILES = {
    "src/main/java/com/combinate/visuals/config/VisualConfig.java": """package com.combinate.visuals.config;

public class VisualConfig {
    // Visual
    public static boolean fullBright = true;
    public static boolean jumpCircle = true;
    public static boolean motionBlur = true;
    public static float motionBlurStrength = 0.45f;
    public static boolean freeLook = true;
    public static boolean swingAnimation = true;
    public static String swingMode = "SMOOTH";
    public static float handScale = 0.85f;

    // Optimize (FPS Boost)
    public static boolean noParticles = true;
    public static boolean noWeather = true;
    public static boolean smartShadows = true;
    public static boolean noHurtCam = true;

    // Client / AutoSwap
    public static boolean autoSwap = true;
    public static String swapItem = "SPHERE";
    public static boolean swapNotification = true;

    // HUD
    public static boolean watermark = true;
    public static boolean targetHud = true;
    public static boolean keystrokes = true;
    public static boolean armorHud = true;
    public static boolean potionsHud = true;
    public static boolean coordsHud = true;

    public static int watermarkX = 8, watermarkY = 8;
    public static int keystrokesX = 8, keystrokesY = 38;
    public static int potionsX = 8, potionsY = 128;
    public static int coordsX = 8, coordsY = 210;

    // Cosmetics
    public static boolean cosmeticsEnabled = true;
    public static String activeHat = "USHANKA"; // "NONE", "USHANKA", "HALO", "HORNS"
    public static String activePet = "DOOR";    // "NONE", "DOOR", "GHOST", "CUBE"
    public static String activeBack = "TENTACLES"; // "NONE", "TENTACLES", "WINGS", "CAPE"
}
""",
    "src/main/java/com/combinate/visuals/module/BindManager.java": """package com.combinate.visuals.module;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

public class BindManager {
    private static final Map<String, Integer> BINDS = new HashMap<>();
    private static final Map<String, Runnable> ACTIONS = new HashMap<>();
    private static final Set<String> PRESSED = new HashSet<>();

    static {
        BINDS.put("Auto Swap", GLFW.GLFW_KEY_X);
        BINDS.put("FreeLook", GLFW.GLFW_KEY_LEFT_ALT);
    }

    public static void registerAction(String id, Runnable action) {
        ACTIONS.put(id, action);
    }

    public static void setKeyBind(String id, int keyCode) {
        if (keyCode == GLFW.GLFW_KEY_ESCAPE || keyCode == GLFW.GLFW_KEY_DELETE) {
            BINDS.remove(id);
        } else {
            BINDS.put(id, keyCode);
        }
    }

    public static void setMouseBind(String id, int button) {
        BINDS.put(id, -100 - button);
    }

    public static int getRawBind(String id) {
        return BINDS.getOrDefault(id, -1);
    }

    public static String getBindName(String id) {
        int code = getRawBind(id);
        if (code == -1) return "";
        if (code <= -100) {
            int btn = -100 - code;
            return switch (btn) {
                case 0 -> "LMB"; case 1 -> "RMB"; case 2 -> "MMB"; case 3 -> "M4"; case 4 -> "M5";
                default -> "M" + (btn + 1);
            };
        }
        return InputUtil.fromKeyCode(code, 0).getLocalizedText().getString().toUpperCase();
    }

    public static boolean isBindDown(String id) {
        int code = getRawBind(id);
        if (code == -1) return false;
        MinecraftClient client = MinecraftClient.getInstance();
        if (client.getWindow() == null) return false;
        long h = client.getWindow().getHandle();
        if (code <= -100) return GLFW.glfwGetMouseButton(h, -100 - code) == GLFW.GLFW_PRESS;
        return InputUtil.isKeyPressed(h, code);
    }

    public static void tick() {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client.player == null || client.currentScreen != null) return;
        for (String mod : BINDS.keySet()) {
            if ("FreeLook".equals(mod)) continue;
            boolean down = isBindDown(mod);
            if (down && !PRESSED.contains(mod)) {
                PRESSED.add(mod);
                Runnable act = ACTIONS.get(mod);
                if (act != null) act.run();
            } else if (!down) {
                PRESSED.remove(mod);
            }
        }
    }
}
""",
    "src/main/java/com/combinate/visuals/module/AutoSwapHandler.java": """package com.combinate.visuals.module;

