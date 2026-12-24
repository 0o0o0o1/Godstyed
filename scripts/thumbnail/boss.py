# 셔터 갑각 조립 (thumb_lib 를 먼저 exec)
GLOW = {"GlowRed": ("ff2614", 9.0), "GlowOrange": ("ff7a1e", 5.0), "Rift": ("c23cff", 5.0), "Buttons": ("ffa05a", 4.0)}
ROUGH = {"130819434292590": (0.72, 0.35), "71344306489803": (0.5, 0.55), "86877704493637": (0.38, 0.8), "103779508826333": (0.55, 0.2),
         "120359860947298": (0.55, 0.35), "117194371839595": (0.6, 0.0), "81287712516174": (0.5, 0.1)}  # 그림: (거칠기, 금속)


def build_boss(store, pose, root, glow=1.0, gain=1.0, where="Boss"):
    out, rest = fk(store, "boss", pose, root)
    miss = []
    for p in store.j["parts"]:
        if p["k"] != "boss" or p["cl"] != "MeshPart" or p["t"] >= 0.99:
            continue
        me = store.mesh(p, 32)
        if me is None or p["n"] not in out:
            miss.append(p["n"])
            continue
        tag = p["n"].split("__")[-1]
        if p["m"] == "Neon":
            hx, s = GLOW.get(tag, (p["col"], 5.0))
            m = material("boss_" + tag, srgb(hx), emit=srgb(hx), estr=s * glow)
        elif p["m"] == "Glass":
            m = material("boss_glass", srgb(p["col"]), tex=tex_path("79987814780129"), rough=0.15, alpha=0.65, emit=srgb("ff3a1c"), estr=1.2 * glow)
        else:
            t = "".join(c for c in p["tex"] if c.isdigit())
            r, k = ROUGH.get(t, (0.6, 0.2))
            m = material("boss_" + (t or tag), srgb(p["col"]), tex=tex_path(p["tex"]) if t else None, rough=r, metal=k, gain=gain)
        put("B_" + p["n"], me, m, out[p["n"]], where)
    return out, miss
