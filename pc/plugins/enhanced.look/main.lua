-- enhanced.look: the page Options > Look. "Look" sets a group of the game's settings at once (all of them stay on their own pages and can be
-- changed there; then Look shows Own mix). "Quality" sets what costs the graphics card time, for the remastered look only.
local M = {}

M.LOOKS = {
  original = { -- the PlayStation's picture
    view_aspect = "4_3", internal_resolution = 1, aa = "off", msaa = "off", ssaa = "off",
    perspective_textures = false, subpixel = false, smooth_textures = "pixels", interpolate = false, dust = "off",
    lighting_preset = "original",
    ui_menus = "original", ui_text = "original_glyphs", ui_upscale = "nearest", ui_lines = "legacy", ui_bubbles = "original",
    ui_subpixel = false, hud_figure = "sprite", button_prompts = "original_glyphs", enh_soft_light = false, emissive = 0, enh_small_light = false,
  },
  remastered = { -- fine textures since build 12; the pixels are one choice away: Graphics > Textures
    view_aspect = "auto", aa = "smaa", ssaa = "off",
    perspective_textures = true, subpixel = true, smooth_textures = "fine", interpolate = true, dust = "low",
    ui_menus = "modern", ui_text = "modern_fonts", ui_upscale = "mmpx", ui_lines = "joined", ui_bubbles = "vector",
    ui_subpixel = true, hud_figure = "auto", button_prompts = "auto", enh_soft_light = false, emissive = 1, -- (soft light: off since build 13, spells and glows were paler than on the PlayStation)
  },
}
-- Measured without a speed limit at 1920 x 1080 on a GTX 1650, room 9/3, as a share of full speed: handheld 156 %, balanced 134 %, high 53 %.
-- The haze costs the most, then the bounced light, then the corner shading (ao): balanced goes without the three.
M.QUALITY = {
  low = { smooth_textures = "soft", internal_resolution = 2, msaa = "off", lighting_preset = "low", ao = false, enh_small_light = true, interpolate = false },
  handheld = { internal_resolution = 2, msaa = "off", lighting_preset = "low", ao = false, enh_small_light = true },
  balanced = { internal_resolution = 3, msaa = "off", lighting_preset = "medium", gi_method = "off", haze = "off", ao = false, enh_small_light = false },
  fine = { internal_resolution = 4, msaa = "off", lighting_preset = "medium", gi_method = "off", haze = "off", ao = true, enh_small_light = false },
  high = { internal_resolution = 4, msaa = "4x", lighting_preset = "high", enh_small_light = false },
}
-- lighting_preset first: it sets other keys; the resolution and what goes with it last: new picture memory takes long, and a plugin's call that takes too long is cut off
M.ORDER = { "lighting_preset", "gi_method", "haze", "ao", "view_aspect", "aa", "perspective_textures", "subpixel", "smooth_textures",
  "interpolate", "dust", "ui_menus", "ui_text", "ui_upscale", "ui_lines", "ui_bubbles", "ui_subpixel", "hud_figure", "button_prompts", "enh_soft_light", "emissive", "enh_small_light", "ssaa", "msaa", "internal_resolution" }

function M.wanted(look, quality)
  local set = {}
  for k, v in pairs(M.LOOKS[look] or {}) do set[k] = v end
  if look == "remastered" then for k, v in pairs(M.QUALITY[quality] or {}) do set[k] = v end end
  return set
end

local LOOK, QUALITY = "plugin:enhanced.look/look", "plugin:enhanced.look/quality"
local failed = {}

function M.apply(look, quality)
  local set = M.wanted(look, quality)
  failed = {}
  for _, key in ipairs(M.ORDER) do
    if set[key] ~= nil and rood.settings.get(key) ~= set[key] then
      local ok, why = pcall(rood.settings.set, key, set[key])
      if not ok then failed[key] = tostring(why) end -- (a choice this graphics card cannot run keeps its value)
    end
  end
  return failed
end
M.failed = function() return failed end

rood.menu.page{ id = "look", title = "Look", help = "The original picture or the remastered one.", group = "system", before = "rood.options/gameplay",
  rows = {
    { define = "look", kind = "choice", options = { "original", "remastered", "own_mix" }, default = "own_mix", label = "Look",
      help = "Remastered: wide picture, high resolution, smooth motion, new light, menus and fonts. Original: as on the PlayStation." },
    { define = "quality", kind = "choice", options = { "low", "handheld", "balanced", "fine", "high" }, default = "balanced", label = "Quality",
      help = "For the remastered look. Low: Handheld without the smooth motion. Handheld: Steam Deck. Balanced: a GTX 1650. Fine, High: stronger graphics cards." },
  } }

rood.settings.on_change(LOOK, function(value)
  if value ~= "own_mix" then M.apply(value, rood.settings.get(QUALITY)) end
end)
rood.settings.on_change(QUALITY, function(value)
  if rood.settings.get(LOOK) == "remastered" then M.apply("remastered", value) end
end)
-- A setting changed on its own page: the look is the player's own mix now
for _, key in ipairs(M.ORDER) do
  rood.settings.on_change(key, function(value)
    local look = rood.settings.get(LOOK)
    if look == "own_mix" then return end
    if key == "lighting_preset" and value == "custom" then return end -- (its parts are watched below)
    local want = M.wanted(look, rood.settings.get(QUALITY))[key]
    if want ~= nil and value ~= want and not failed[key] then
      rood.log("own mix: " .. key .. " is " .. tostring(value) .. ", the look has " .. tostring(want))
      rood.settings.set(LOOK, "own_mix")
    end
  end)
end

return M
