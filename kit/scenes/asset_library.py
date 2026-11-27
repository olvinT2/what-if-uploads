"""Save every reusable asset into one .blend (one collection per asset, laid out on a grid)
so future episodes can Append/Link them: File > Append > larp_asset_library.blend > Collection."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bpy
import larp_assets as A
import larp_world as W
import textures as T
import screens as S

A.clear_scene()
A.setup_render(bpy.context.scene, samples=16, pct=50)
A.world("#C9D8E6", 0.45, backdrop="#7F97AE")
A.sun((-0.62, 0.42, -0.66), energy=5.0, angle=3)
tex = os.path.join(ROOT, "assets", "textures")
bed = A.build_bedroom(screen_img=os.path.join(tex, "wallet_43.png"),
                      poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])
A.Boy("Hero_Boy", loc=(4, -4, 0)).pose(A.POSES["stand"])
A.Boy("Hero_Boy_Rich", loc=(5, -4, 0), sunglasses=True, chain=True).pose(A.POSES["stand"])
A.Boy("NPC_Friend", loc=(6, -4, 0), hair="curly", hood=False,
      colors={"hoodie": "#E58E5A", "hoodie_dk": "#C9744A", "pants": "#5B6F8C", "hair": "#3B2A20", "skin": "#C68A5E"}).pose(A.POSES["stand"])
A.Boy("NPC_Mom", loc=(7, -4, 0), hair="long", hood=False,
      colors={"hoodie": "#C9798A", "hoodie_dk": "#B3667A", "pants": "#4F5866", "hair": "#4A3326", "skin": "#EAC0A0"}).pose(A.POSES["stand"])
A.Boy("NPC_Dad", loc=(8, -4, 0), hair="buzz", hood=False,
      colors={"hoodie": "#6C8FB3", "hoodie_dk": "#5A7BA0", "pants": "#4A4F59", "hair": "#2B2522", "skin": "#E2B18F"}).pose(A.POSES["stand"])
W.lux_apartment((40, 0, 0), coll=A._coll("Set_LuxPenthouse"))
W.classroom((60, 0, 0), coll=A._coll("Set_Classroom"))
W.dining_room((80, 0, 0), coll=A._coll("Set_Dining"))
W.rooftop((100, 0, 0), coll=A._coll("Set_Rooftop"))
W.luxury_tower((140, 0, 0), coll=A._coll("Set_LuxuryTower"))
pc = A._coll("Props")
W.car("Prop_Car", (0, -14, 0), 90, coll=pc)
W.car("Prop_SportsCar", (6, -14, 0), 90, "#E9B949", coll=pc, sporty=True)
W.tree("Prop_Tree", (12, -14, 0), coll=pc)
W.streetlight("Prop_StreetLight", (15, -14, 0), coll=pc)
W.phone("Prop_Phone", loc=(18, -14, 1), coll=pc)
W.money_stack("Prop_Cash", (20, -14, 0), coll=pc)
W.candlestick("Prop_RedCandle", (24, -14, 0), h=5, coll=pc)
W.candlestick("Prop_GreenCandle", (27, -14, 0), h=5, col="#5BC27A", coll=pc)
W.noodle_cup("Prop_Noodles", (30, -14, 0), coll=pc)
W.build_city((0, 300, 0), R=2, seed=5, coll_name="Set_City")
bpy.ops.file.pack_all()
out = os.path.join(ROOT, "assets", "larp_asset_library.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("saved", out)
