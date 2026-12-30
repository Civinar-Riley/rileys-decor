"""从模组实际使用的 PNG 检查连铺边缘。运行 python tools/textures/test_tiling.py。"""
from pathlib import Path
from statistics import mean
import unittest

from PIL import Image, ImageStat

from generate import TEXTURES


BLOCKS = Path(__file__).resolve().parents[2] / "src/main/resources/assets/rileys_decor/textures/block"


def read(name):
    with Image.open(BLOCKS / f"{name}.png") as img:
        return img.convert("RGBA")


class TilingTest(unittest.TestCase):
    def test_all_texture_formats(self):
        textures = sorted(BLOCKS.glob("*.png"))
        self.assertTrue(set(TEXTURES).issubset({path.stem for path in textures}), "缺少整面贴图")
        for path in textures:
            img = read(path.stem)
            self.assertEqual(img.size, (16, 16), path.name)
            alpha = img.getchannel("A")
            self.assertTrue(all(a in (0, 255) for _, a in alpha.getcolors()), path.name)

    def test_no_double_dark_borders(self):
        # 只有整面铺贴的材质才会直接相邻。立体家具按模型 UV 在 test_porch.py 中拼接。
        for name in TEXTURES:
            img = read(name)
            light = img.convert("L")
            alpha = img.getchannel("A")
            average = ImageStat.Stat(light, mask=alpha).mean[0]
            for axis in ("左右", "上下"):
                with self.subTest(texture=name, axis=axis):
                    edges = [mean(light.getpixel((x, y)) for y in range(16)) for x in (0, 15)]
                    self.assertGreaterEqual(max(edges), average - 20, "拼接处两侧都出现整条暗边")
                light = light.transpose(Image.Transpose.TRANSPOSE)

    def test_lattice_bar_width(self):
        # 以穿过窗洞的横、竖截面测量两格相接处和内部的棂条。
        for face in ("side", "top"):
            alpha = read("lattice_window_" + face).getchannel("A")
            for _ in range(2):
                line = [alpha.getpixel((i, 2)) for i in range(16)]
                self.assertEqual(line[-2:] + line[:2], [0, 255, 255, 0])
                for i, value in enumerate(line):
                    if value:
                        self.assertEqual(bool(line[i - 1]) + bool(line[(i + 1) % 16]), 1)
                alpha = alpha.transpose(Image.Transpose.TRANSPOSE)

    def test_stone_inlay_crosses_every_edge(self):
        # 整砖与柱础的凹槽深浅不同，但相接处的位置必须一致。
        for name in ("stone_plinth_top", "meander_stone_bricks_top"):
            light = read(name).convert("L")
            for _ in range(2):
                for x in (0, 15):
                    grooves = [i for i in range(16) if light.getpixel((x, i)) < 110]
                    self.assertEqual(grooves, [6, 9], name)
                light = light.transpose(Image.Transpose.TRANSPOSE)

    def test_staggered_brick_courses(self):
        light = read("meander_stone_bricks_side").convert("L")
        # 两层均只有一条单像素竖灰缝，且两缝错开半砖。
        joints = []
        for top in (0, 8):
            cols = [x for x in range(16) if max(light.getpixel((x, y)) for y in range(top, top + 7)) < 95]
            self.assertEqual(len(cols), 1)
            joints.append(cols[0])
        self.assertEqual(abs(joints[0] - joints[1]), 8)


if __name__ == "__main__":
    unittest.main()
