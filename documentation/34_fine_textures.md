# Build 12: fine textures (2026-12-27)

The aim: less pixelation on characters and rooms in the enhanced modes.

- **Setting** System > Graphics > Textures (`smooth_textures`): 0 Pixels, 1 Soft (bilinear, was there before as "Smooth textures"), 2 Fine (new). The remastered look uses Fine, its quality Low uses Soft, the original look Pixels. Settings from before are changed once (`play.sh`, `play.bat`: `.textures_12`).
- **How Fine works** (`pc/apply.py`, `native_frag.glsl`): where a texel is larger than a pixel, the twelve texels around the place are weighed by a kernel turned and stretched along the edge there, then held within the four nearest. After EASU of AMD FidelityFX Super Resolution 1.0 (MIT, `pc/licenses/fsr1.txt`), on the texture itself. See-through texels take no part; cut-outs (hair) keep their outline. Glow, water and stone detail still use the texel itself.
- **Fine enlarging** (`enh_fine_scale`, System > Enhanced help, on; works with Faster light, so at Handheld and Low): Handheld draws 448 lines and the Deck has 800. The picture went over 560 lines with two plain filters, which kept the steps of every outline. Now the light is worked out at 448 lines, SMAA smooths the edges there, and the picture is enlarged along its edges with the same kernel (`downsample.glsl`). About 30 % fewer pixels to light. Text and menus stay at the screen's own size.
