"""编译宿主绘字函数与真实词库，核对文字及绘制参数的传递。"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts import imgui_patches
from scripts.translation_assets import generateTranslation

ROOT = Path(__file__).resolve().parents[1]
COMPILE_TIMEOUT_SECONDS = 240
RUN_TIMEOUT_SECONDS = 30
BINDING_FILE = Path("src/mods/bindings/ImGui.cpp")
# 固定官方 Nightly 01473 的 c79beac7c6e7cc9b12c4931006fba33d731a5adf 原始函数体。
# 完整上游在本机可用时，测试直接从原文件提取。
BINDING_FIXTURE = """#include "REFramework.hpp"
namespace api::draw {
void world_text(const char* text, sol::object world_pos_object, sol::object color_obj) {
    auto screen_pos = world_to_screen(world_pos_object);

    if (!screen_pos) {
        return;
    }

    const ImU32 color = color_obj.is<ImU32>() ? color_obj.as<ImU32>() : 0xFFFFFFFF;
    auto draw_list = ImGui::GetBackgroundDrawList();
    draw_list->AddText(ImVec2{screen_pos->x, screen_pos->y}, color, text);
}

void text(const char* text, float x, float y, ImU32 color) {
    ImGui::GetBackgroundDrawList()->AddText(ImVec2{x, y}, color, text);
}
}
"""
DRAW_STUB = """#pragma once
#include <optional>
#include <string>
#include <stdexcept>
using ImU32 = unsigned int;
struct ImVec2 { float x, y; };
namespace sol {
struct object {
    bool visible = false;
    float x = 0.0f, y = 0.0f;
    std::optional<ImU32> color;
    object() = default;
    object(bool shown, float left, float top) : visible(shown), x(left), y(top) {}
    object(ImU32 value) : color(value) {}
    template <class T> bool is() const { return color.has_value(); }
    template <class T> T as() const { return static_cast<T>(color.value()); }
};
}
struct DrawRecord {
    int calls = 0;
    ImVec2 point{};
    ImU32 color{};
    std::string value;
    bool nullText = false;
    void AddText(ImVec2 position, ImU32 shade, const char* text) {
        ++calls; point = position; color = shade;
        nullText = text == nullptr; value = text ? text : "";
    }
};
inline DrawRecord record;
namespace ImGui { inline DrawRecord* GetBackgroundDrawList() { return &record; } }
namespace api::draw {
inline std::optional<ImVec2> world_to_screen(sol::object position) {
    if (!position.visible) return std::nullopt;
    return ImVec2{position.x, position.y};
}
}
"""
NATIVE_PROBE = """#include "Translation.hpp"
#include "REFramework.hpp"
#include "bindings.cpp"
#include <iostream>

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

void checkScreenDraw() {
    api::draw::text("p2p disabled", 12.5f, -8.0f, 0xAABBCCDD);
    require(record.value == "P2P 已关闭", "screen text must receive UTF-8 translation");
    require(record.point.x == 12.5f && record.point.y == -8.0f, "screen coordinates changed");
    require(record.color == 0xAABBCCDD, "screen color changed");
    api::draw::text("Unlisted 42%", 0.0f, 1.0f, 0x11223344);
    require(record.value == "Unlisted 42%", "unmatched text changed");
    require(record.point.y == 1.0f && record.color == 0x11223344, "unmatched parameters changed");
    api::draw::text(nullptr, 3.0f, 4.0f, 0xFFFFFFFF);
    require(record.nullText, "null pointer must pass through unchanged");
    api::draw::text("", 5.0f, 6.0f, 0xFFFFFFFF);
    require(!record.nullText && record.value.empty(), "empty text changed");
}

void checkWorldDraw() {
    const auto before = record.calls;
    api::draw::world_text("p2p enabled (def)", {false, 1.0f, 2.0f}, 0x12345678);
    require(record.calls == before, "off-screen label must remain hidden");
    api::draw::world_text("p2p enabled (def)", {true, -12.0f, 6.25f}, 0x98765432);
    require(record.calls == before + 1, "world label drawn more than once");
    require(record.value == "P2P 已开启（默认模式）", "world text must receive UTF-8 translation");
    require(record.point.x == -12.0f && record.point.y == 6.25f, "world projection changed");
    require(record.color == 0x98765432, "world color changed");
    api::draw::world_text("Unlisted world text", {true, 2.0f, 3.0f}, {});
    require(record.value == "Unlisted world text", "unmatched world text changed");
    require(record.color == 0xFFFFFFFF, "default world color changed");
    api::draw::world_text("p2p enabled (def)", {true, 4.0f, 5.0f}, {});
    require(record.value == "P2P 已开启（默认模式）", "default-color text not translated");
    require(record.color == 0xFFFFFFFF, "omitted Lua color must remain visible");
    api::draw::world_text("p2p enabled (def)", {true, 4.0f, 5.0f}, ImU32{0});
    require(record.color == 0, "explicit transparent color changed");
}

int main() {
    reframework::translation::startup();
    checkScreenDraw();
    checkWorldDraw();
    std::cout << "Lua draw translation checks passed\\n";
}
"""


def compilerCommand():
    compiler = os.environ.get("REF_TEST_CXX") or shutil.which("g++") or shutil.which("clang++")
    if not compiler:
        if os.environ.get("REQUIRE_NATIVE_TESTS") == "1":
            raise RuntimeError("缺少 C++ 编译器，不能省略绘字入口验证。")
        raise unittest.SkipTest("缺少 C++ 编译器，请设置 REF_TEST_CXX。")
    if Path(compiler).suffix == ".py":
        return [sys.executable, compiler]
    return [compiler, "c++"] if Path(compiler).stem == "zig" else [compiler]


def extractFunction(content, signature):
    start = content.index(signature)
    depth = 0
    for end in range(start + len(signature) - 1, len(content)):
        depth += (content[end] == "{") - (content[end] == "}")
        if not depth:
            return content[start : end + 1]
    raise ValueError("上游绘字函数不完整。")


def upstreamFixture():
    configured = os.environ.get("REF_BINDING_TEST_SOURCE")
    path = Path(configured) if configured else ROOT / "REFramework-src" / BINDING_FILE
    if not path.is_file():
        return BINDING_FIXTURE
    source = path.read_text("utf8")
    functions = [extractFunction(source, signature) for signature in imgui_patches.LUA_DRAW_SIGNATURES]
    return '#include "REFramework.hpp"\nnamespace api::draw {\n' + "\n".join(functions) + "\n}\n"


def writeBinding(directory, content):
    path = directory / BINDING_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf8")
    return path


class LuaDrawTranslationTests(unittest.TestCase):
    def testPatchCanBeReappliedWithoutChangingOtherBindings(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            source = upstreamFixture() + "\nvoid unrelated() {}\n"
            path = writeBinding(directory, source)
            imgui_patches.patchLuaDrawText(directory)
            patched = path.read_text("utf8")
            self.assertIn("void unrelated() {}", patched)
            self.assertEqual(patched.count(imgui_patches.LUA_DRAW_TRANSLATION), 2)
            restored = patched.replace(imgui_patches.LUA_DRAW_TRANSLATION, "").replace(
                '#include "Translation.hpp"\n' + imgui_patches.LUA_DRAW_MARKER + "\n", ""
            )
            self.assertEqual(restored, source)
            imgui_patches.patchLuaDrawText(directory)
            self.assertEqual(path.read_text("utf8"), patched)

    def testPatchRejectsChangedMissingOrInconsistentUpstream(self):
        signature = imgui_patches.LUA_DRAW_SIGNATURES[0]
        original = imgui_patches.LUA_DRAW_CALLS[0]
        sources = [
            BINDING_FIXTURE.replace(signature, signature.replace("sol::object color_obj", "ImU32 color")),
            BINDING_FIXTURE.replace(original, ""),
            BINDING_FIXTURE + signature,
            BINDING_FIXTURE.replace(imgui_patches.LUA_DRAW_INCLUDE, ""),
            BINDING_FIXTURE + imgui_patches.LUA_DRAW_MARKER,
            BINDING_FIXTURE.replace(original, imgui_patches.LUA_DRAW_TRANSLATION + original),
        ]
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for source in sources:
                with self.subTest(source=source[-60:]):
                    path = writeBinding(directory, source)
                    with self.assertRaises(ValueError):
                        imgui_patches.patchLuaDrawText(directory)
                    self.assertEqual(path.read_text("utf8"), source)

    def testNativeBindingsPassTranslatedTextAndOriginalDrawingArguments(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            path = writeBinding(directory, upstreamFixture())
            imgui_patches.patchLuaDrawText(directory)
            (directory / "bindings.cpp").write_text(path.read_text("utf8"), encoding="utf8")
            (directory / "REFramework.hpp").write_text(DRAW_STUB, encoding="utf8")
            (directory / "probe.cpp").write_text(NATIVE_PROBE, encoding="utf8")
            generateTranslation(
                {"p2p disabled": "P2P 已关闭", "p2p enabled (def)": "P2P 已开启（默认模式）"}, {}, directory
            )
            executable = directory / ("check.exe" if os.name == "nt" else "check")
            command = compilerCommand() + [
                "-std=c++20",
                "-DREF_TRANSLATION_TEST",
                "-I",
                str(directory),
                str(directory / "Translation.cpp"),
                str(directory / "probe.cpp"),
                "-o",
                str(executable),
            ]
            compilation = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf8",
                errors="replace",
                timeout=COMPILE_TIMEOUT_SECONDS,
            )
            self.assertEqual(compilation.returncode, 0, compilation.stderr)
            result = subprocess.run(
                [str(executable)], capture_output=True, text=True, timeout=RUN_TIMEOUT_SECONDS
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Lua draw translation checks passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
