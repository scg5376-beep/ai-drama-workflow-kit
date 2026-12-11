# 장소 3D 배치(프리비즈) — 방 크기·문·창·큰 가구·인물 자리·카메라를 숫자로 세우고, 카메라마다 구도 그림을 뽑는다. 돈 0.
# 이 구도 그림을 시작 그림의 «배치 참고»로 첨부하면 컷마다 방 구조가 바뀌는 사고가 줄어든다.
#
#   "<블렌더 경로>" -b --python 도구/블렌더_구도.py -- <장소설정.json> <출력폴더>
#   예) "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --python 도구/블렌더_구도.py -- 도구/장소설정_예시.json 마스터피스/장소/R1_카페/3D
#   (블렌더 경로는 docs/경로대장.md «프로그램» 표)
#
# 장소설정.json (단위 m, 바닥 가운데 = 0,0 · X 오른쪽 · Y 안쪽 · Z 위) — 도구/장소설정_예시.json 참고
#   "방":    {"가로": 6, "세로": 5, "높이": 2.4}
#   "문·창": [{"벽": "뒤|앞|왼|오른", "위치": 1.0, "폭": 0.9, "종류": "문|창"}]
#   "가구":  [{"이름": "탁자", "x": 0, "y": 0.5, "가로": 1.2, "세로": 0.7, "높이": 0.75, "색": [0.6,0.45,0.3]}]
#   "인물":  [{"이름": "A", "x": -0.6, "y": 0.5, "방향": 90, "키": 1.62, "자세": "서기|앉기", "색": [0.9,0.5,0.5]}]
#   "카메라": [{"이름": "C1_투샷", "x": 0, "y": -3.5, "z": 1.35, "보는곳": [0, 0.5, 1.1], "렌즈": 85}]
#   렌즈: 인물 컷은 70~85mm(망원)를 기본으로 — 가까이서 넓은 렌즈는 얼굴이 길쭉해진다.
import bpy, json, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(argv) < 2:
    raise SystemExit("사용법: blender -b --python 도구/블렌더_구도.py -- <장소설정.json> <출력폴더>")
cfg = json.load(open(argv[0], encoding="utf-8"))
OUT = os.path.abspath(argv[1]); os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
_mats = {}


def mat(rgb):
    key = tuple(round(c, 3) for c in rgb)
    if key not in _mats:
        m = bpy.data.materials.new(f"m{len(_mats)}"); m.diffuse_color = (*key, 1.0); _mats[key] = m
    return _mats[key]


def box(name, cx, cy, cz, sx, sy, sz, rgb):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz))
    o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    o.data.materials.append(mat(rgb)); return o


room = cfg["방"]; W, D, H = room["가로"], room["세로"], room.get("높이", 2.4); T = 0.12
WALL, FLOOR = room.get("벽색", [0.86, 0.82, 0.74]), room.get("바닥색", [0.5, 0.38, 0.26])
box("바닥", 0, 0, -0.01, W, D, 0.02, FLOOR)

# 벽: 문·창 자리를 비워 가며 조각으로 세운다
holes = {}
for h in cfg.get("문·창", []):
    holes.setdefault(h["벽"], []).append(h)
walls = {"뒤": ("x", D / 2, W), "앞": ("x", -D / 2, W), "왼": ("y", -W / 2, D), "오른": ("y", W / 2, D)}
for side, (axis, c, length) in walls.items():
    if side == "앞" and not room.get("앞벽", False):
        continue                       # 카메라가 보통 앞쪽에 있으므로 앞벽은 기본으로 세우지 않음
    cuts = sorted(holes.get(side, []), key=lambda h: h["위치"])
    a = -length / 2
    segs = []
    for h in cuts:
        s, e = h["위치"] - h["폭"] / 2, h["위치"] + h["폭"] / 2
        segs.append((a, s, 0, H)); a = e
        if h["종류"] == "창":
            segs += [(s, e, 0, 0.9), (s, e, 2.1, H)]
        else:
            segs.append((s, e, 2.1, H))
    segs.append((a, length / 2, 0, H))
    for i, (s, e, z0, z1) in enumerate(segs):
        if e - s < 0.01:
            continue
        m, L, zc, zh = (s + e) / 2, e - s, (z0 + z1) / 2, z1 - z0
        if axis == "x":
            box(f"벽_{side}{i}", m, c, zc, L, T, zh, WALL)
        else:
            box(f"벽_{side}{i}", c, m, zc, T, L, zh, WALL)
    for h in cuts:
        if h["종류"] == "창":
            p = h["위치"]
            loc = (p, c, 1.5) if axis == "x" else (c, p, 1.5)
            sz = (h["폭"], 0.02, 1.2) if axis == "x" else (0.02, h["폭"], 1.2)
            box(f"유리_{side}", *loc, *sz, [0.62, 0.78, 0.9])

for g in cfg.get("가구", []):
    hgt = g.get("높이", 0.75)
    box(g["이름"], g["x"], g["y"], hgt / 2, g["가로"], g["세로"], hgt, g.get("색", [0.6, 0.45, 0.3]))

# 인물: 몸통(원기둥) + 머리(구) + 코 방향 표시 — 얼굴 방향과 좌우를 보기 위한 마네킹
for p in cfg.get("인물", []):
    k = p.get("키", 1.65); sit = p.get("자세", "서기") == "앉기"; rgb = p.get("색", [0.85, 0.55, 0.5])
    body_h = k * (0.5 if sit else 0.8); base = 0.45 if sit else 0.0
    bpy.ops.mesh.primitive_cylinder_add(radius=k * 0.11, depth=body_h, location=(p["x"], p["y"], base + body_h / 2))
    b = bpy.context.active_object; b.name = f"인물_{p['이름']}"; b.data.materials.append(mat(rgb))
    hz = base + body_h + k * 0.08
    bpy.ops.mesh.primitive_uv_sphere_add(radius=k * 0.075, location=(p["x"], p["y"], hz))
    bpy.context.active_object.data.materials.append(mat(rgb))
    ang = math.radians(p.get("방향", 90))       # 0 = 오른쪽(+X), 90 = 안쪽(+Y), 270 = 카메라 쪽(-Y)
    nx, ny = p["x"] + math.cos(ang) * k * 0.08, p["y"] + math.sin(ang) * k * 0.08
    bpy.ops.mesh.primitive_cone_add(radius1=k * 0.02, depth=k * 0.05, location=(nx, ny, hz),
                                    rotation=(0, math.pi / 2, ang))
    bpy.context.active_object.data.materials.append(mat([0.1, 0.1, 0.1]))

# 빛·렌더 설정 — 빠른 단색(워크벤치) 렌더
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
sc.display.shading.show_shadows = True
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.image_settings.file_format = "PNG"

for c in cfg.get("카메라", []):
    cam_data = bpy.data.cameras.new(c["이름"]); cam_data.lens = c.get("렌즈", 85)
    cam = bpy.data.objects.new(c["이름"], cam_data); sc.collection.objects.link(cam)
    cam.location = (c["x"], c["y"], c.get("z", 1.35))
    d = Vector(c.get("보는곳", [0, 0, 1.1])) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = os.path.join(OUT, f"{c['이름']}.png")
    bpy.ops.render.render(write_still=True)
    print("구도:", sc.render.filepath)

# 위에서 내려다본 평면도 한 장(동선·180도 선 확인용)
top = bpy.data.cameras.new("평면도"); top.type = "ORTHO"; top.ortho_scale = max(W, D) * 1.15
tc = bpy.data.objects.new("평면도", top); sc.collection.objects.link(tc)
tc.location = (0, 0, 20); tc.rotation_euler = (0, 0, 0); sc.camera = tc
sc.render.filepath = os.path.join(OUT, "_평면도.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "배치.blend"))
print("평면도·blend:", OUT)
