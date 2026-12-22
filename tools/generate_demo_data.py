#!/usr/bin/env python3
"""华夏总谱 demo 模拟数据生成器。

数据全部虚构。头像与图片不用真实照片，按「名字 + 颜色模板」生成 SVG。
运行：python3 tools/generate_demo_data.py
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
AVATARS = ROOT / "assets" / "avatars"
PHOTOS = ROOT / "assets" / "photos"

# 中式色板：同名同色，不同名字按哈希散开
PALETTE = [
    ("赭石", "#9c5b3c"), ("朱砂", "#9c3b2c"), ("黛青", "#3f5a63"),
    ("竹青", "#6b7f5c"), ("秋香", "#a68a3e"), ("月白", "#7b8fa3"),
    ("檀色", "#8a5a54"), ("松花", "#b08947"), ("藕荷", "#9c7a89"),
    ("苍绿", "#5f7261"), ("柿红", "#a34a35"), ("靛蓝", "#4a5d7a"),
]

SURNAMES = [
    ("何", "he", 6, "庐江堂"), ("王", "wang", 5, "太原堂"),
    ("张", "zhang", 5, "清河堂"), ("刘", "liu", 4, "彭城堂"),
    ("陈", "chen", 4, "颍川堂"), ("杨", "yang", 3, "弘农堂"),
    ("赵", "zhao", 3, "天水堂"), ("黄", "huang", 3, "江夏堂"),
    ("周", "zhou", 2, "汝南堂"), ("吴", "wu", 1, "延陵堂"),
    ("徐", "xu", 1, "东海堂"), ("孙", "sun", 1, "乐安堂"),
]
PLACES = ["怀宁", "桐城", "潜山", "岳西", "望江", "宿松", "太湖", "安庆", "池州", "六安"]
BOOK_WORDS = ["族谱", "家乘", "宗谱", "支谱", "世谱", "家谱"]
GIVEN = ["文渊", "宗翰", "承祖", "廷芳", "绍庭", "鸿钧", "守拙", "砚田", "维桢", "启后",
         "兰谷", "慕周", "静庵", "墨卿", "绳武", "云亭", "济之", "寿岩", "星舟", "嘉谋"]
GIVEN_F = ["淑贞", "婉清", "兰英", "素琴", "月华", "佩兰", "静姝", "慧敏", "芸香", "彩凤",
           "玉梅", "秀芝", "桂芳", "碧云", "瑞莲", "巧珍", "雁玲", "春桃", "秋萍", "冬梅"]


def color_for(name):
    idx = int(hashlib.md5(name.encode("utf-8")).hexdigest()[:8], 16) % len(PALETTE)
    return PALETTE[idx]


# 男女版模板图：男版偏冷色（靛蓝/黛青），女版偏暖色（藕荷/柿红）
PALETTE_MALE = [("黛青", "#3f5a63"), ("靛蓝", "#4a5d7a"), ("苍绿", "#5f7261"), ("竹青", "#6b7f5c")]
PALETTE_FEMALE = [("藕荷", "#9c7a89"), ("柿红", "#a34a35"), ("秋香", "#a68a3e"), ("檀色", "#8a5a54")]


def color_for_gender(name, gender):
    palette = PALETTE_FEMALE if gender == "female" else PALETTE_MALE
    idx = int(hashlib.md5(name.encode("utf-8")).hexdigest()[:8], 16) % len(palette)
    return palette[idx]


def pick(name, options):
    idx = int(hashlib.md5(name.encode("utf-8")).hexdigest()[:8], 16) % len(options)
    return options[idx]


def years_of(person):
    m = re.match(r"(\d{4})—(\d{4})", person.get("years", ""))
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_bundle():
    """把 data/*.json 打包成 data/bundle.js，供 file:// 直接打开时同步加载。"""
    names = ["surnames", "genealogies", "persons", "relations", "sources",
             "media", "memoirs", "evaluations", "users", "lineage", "manifest"]
    obj = {}
    for name in names:
        path = DATA / (name + ".json")
        if path.exists():
            obj[name] = json.loads(path.read_text())
    js = ("/* 由 tools/generate_demo_data.py 生成，勿手改 */\n"
          "window.DEMO_DATA = "
          + json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
          + ";\n")
    (DATA / "bundle.js").write_text(js)
    return len(js)


def write_json(name, obj):
    (DATA / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def make_avatar(name, path, gender="male"):
    cname, color = color_for_gender(name, gender)
    gender_mark = "女" if gender == "female" else "男"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">
  <circle cx="60" cy="60" r="58" fill="#f6f1e6" stroke="{color}" stroke-width="2"/>
  <circle cx="60" cy="60" r="54" fill="{color}" fill-opacity="0.15"/>
  <text x="60" y="74" text-anchor="middle" font-size="54" font-family="serif" fill="{color}">{esc(name[0])}</text>
  <circle cx="98" cy="22" r="13" fill="{color}"/>
  <text x="98" y="27" text-anchor="middle" font-size="13" font-family="sans-serif" fill="#fffdf7">{gender_mark}</text>
  <text x="60" y="107" text-anchor="middle" font-size="9" font-family="sans-serif" fill="{color}">{esc(cname)}</text>
</svg>
'''
    path.write_text(svg)


def make_photo(name, kind, caption, path, gender="male"):
    cname, color = color_for_gender(name, gender)
    gender_mark = "女" if gender == "female" else "男"
    wide = kind in ("family", "video")
    w, h = (600, 400) if wide else (400, 500)
    label = {"portrait": "肖像", "family": "合影", "page": "谱页", "video": "影像"}[kind]
    if kind == "page":
        lines = "".join(
            f'<line x1="{x}" y1="30" x2="{x}" y2="{h-30}" stroke="{color}" stroke-opacity="0.18"/>'
            for x in range(50, w, 46)
        )
    else:
        lines = "".join(
            f'<line x1="0" y1="{y}" x2="{w}" y2="{y-160}" stroke="{color}" stroke-opacity="0.10"/>'
            for y in range(60, h + 160, 60)
        )
    play = ""
    if kind == "video":
        cx, cy = w // 2, h // 2 - 20
        play = f'<circle cx="{cx}" cy="{cy}" r="34" fill="{color}" fill-opacity="0.85"/>' \
               f'<polygon points="{cx-9},{cy-15} {cx-9},{cy+15} {cx+16},{cy}" fill="#fffdf7"/>'
    char = name[0] if not wide else name[:2]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <rect width="{w}" height="{h}" fill="#f6f1e6"/>
  <rect x="8" y="8" width="{w-16}" height="{h-16}" fill="{color}" fill-opacity="0.10" stroke="{color}" stroke-width="2"/>
  {lines}
  <rect x="22" y="22" width="76" height="28" fill="{color}"/>
  <text x="60" y="42" text-anchor="middle" font-size="14" font-family="sans-serif" fill="#fffdf7">{label}</text>
  <circle cx="{w-32}" cy="36" r="14" fill="{color}"/>
  <text x="{w-32}" y="41" text-anchor="middle" font-size="13" font-family="sans-serif" fill="#fffdf7">{gender_mark}</text>
  <text x="{w//2}" y="{h//2 + (24 if wide else 40)}" text-anchor="middle" font-size="{72 if not wide else 84}" font-family="serif" fill="{color}" fill-opacity="0.88">{esc(char)}</text>
  {play}
  <text x="{w//2}" y="{h-34}" text-anchor="middle" font-size="15" font-family="sans-serif" fill="{color}">{esc(caption)}</text>
  <text x="{w//2}" y="{h-14}" text-anchor="middle" font-size="10" font-family="sans-serif" fill="{color}" fill-opacity="0.7">模板图 · {esc(cname)}</text>
</svg>
'''
    path.write_text(svg)


def flatten(lineage):
    out = []

    def walk(p):
        out.append(p)
        for c in p.get("children", []):
            walk(c)

    for root in lineage:
        walk(root)
    return out


def main():
    for d in (DATA, AVATARS, PHOTOS):
        d.mkdir(parents=True, exist_ok=True)

    lineage = json.loads((DATA / "lineage.json").read_text())
    people = flatten(lineage)

    # 姓氏
    surnames = [
        {"id": sid, "name": name, "slug": sid, "hall": hall, "book_count": count}
        for name, sid, count, hall in SURNAMES
    ]
    write_json("surnames.json", surnames)

    # 谱书：主谱 + 各姓示例谱，合计 38 部
    genealogies = []
    for name, sid, count, hall in SURNAMES:
        for i in range(count):
            gid = f"{sid}-2024" if i == 0 else f"{sid}-202{3 - (i % 4)}-{i:02d}"
            if gid == "he-2024":
                title = "怀宁何氏族谱·何家渡股"
                place = "安徽怀宁"
                branch = "何家渡股"
                person_count = len(people)
            else:
                place = pick(gid, PLACES)
                title = f"{place}{name}氏{pick(gid, BOOK_WORDS)}"
                branch = pick(gid + "branch", ["东房", "西房", "中股", "渡口股", "老屋股"])
                person_count = 80 + (int(hashlib.md5(gid.encode()).hexdigest()[:4], 16) % 1800)
            genealogies.append({
                "id": gid,
                "surname_id": sid,
                "name": title,
                "branch": branch,
                "place": place,
                "version": "2024 整理本" if i == 0 else f"202{i % 5} 整理本",
                "editor": f"{name}氏宗谱整理小组",
                "era": "清乾隆三十七年旧谱" if i == 0 else f"清{pick(gid, ['乾隆','道光','光绪','宣统'])}年间旧谱",
                "source_type": pick(gid, ["复印件", "转录本", "原件", "影印本"]),
                "volumes": [
                    {"no": n, "title": t, "pages": p}
                    for n, (t, p) in enumerate([
                        ("谱序与凡例", 12), ("世系总图", 36), ("世系分图", 58),
                        ("人物传记", 44), ("墓志与祠记", 21), ("附录", 9)
                    ], 1)
                ],
                "person_count": person_count,
                "status": "published",
                "visibility": "public",
            })
    write_json("genealogies.json", genealogies)

    # 人物：主谱 35 人（与世系树一致）+ 其他谱各 2 人
    persons = []
    for p in people:
        born, died = years_of(p)
        persons.append({
            "id": "he-2024-" + p["id"],
            "genealogy_id": "he-2024",
            "branch": "何家渡股",
            "name": p["name"],
            "alias": [p["zi"]],
            "gender": "male",
            "birth_year": born,
            "death_year": died,
            "native_place": "安徽怀宁何家渡",
            "rank": p["rank"],
            "spouse": p["spouse"],
            "bio": f"{p['name']}，{p['zi']}，{born}—{died}。{p['rank']}，{p['spouse']}。"
                   f"{p['childInfo']}。原谱称其性温厚，处族中以公，修谱时参与校对。",
            "visibility": "public" if died and died + 50 <= 2026 else "registered",
            "status": "published",
            "version": 1,
            "updated_at": "2026-12-10",
            "contributors": ["he-editor-a"],
            "reviewers": ["he-editor-b"],
        })

    for g in genealogies:
        if g["id"] == "he-2024":
            continue
        for i in range(2):
            surname_char = next(s[0] for s in SURNAMES if s[1] == g["surname_id"])
            pid = f"{g['id']}-p{i+1:04d}"
            # 按 id 哈希分男女，女性用女性名字库，便于演示男女版照片
            gender = "female" if int(hashlib.md5(pid.encode()).hexdigest()[2:4], 16) % 2 else "male"
            pool = GIVEN_F if gender == "female" else GIVEN
            name = surname_char + pick(pid, pool)
            born = 1840 + (int(hashlib.md5(pid.encode()).hexdigest()[:4], 16) % 60)
            died = born + 55 + (int(hashlib.md5(pid.encode()).hexdigest()[4:8], 16) % 25)
            persons.append({
                "id": pid,
                "genealogy_id": g["id"],
                "branch": g["branch"],
                "name": name,
                "alias": [f"字{pick(pid, pool)[:2]}"],
                "gender": gender,
                "birth_year": born,
                "death_year": died,
                "native_place": g["place"],
                "rank": "行一" if i == 0 else "行二",
                "spouse": (f"适{pick(pid+'s', ['刘','王','陈','杨'])}氏" if gender == "female"
                           else f"配{pick(pid+'s', ['刘','王','陈','杨'])}氏"),
                "bio": f"{name}，{g['place']}人。{g['name']}所载，生平以耕读传家，未见仕宦记载。",
                "visibility": "public" if died + 50 <= 2026 else "registered",
                "status": "published",
                "version": 1,
                "updated_at": "2026-12-10",
                "contributors": ["demo-editor"],
                "reviewers": ["demo-reviewer"],
            })
    write_json("persons.json", persons)

    # 关系：主谱父子 + 配偶；其他谱父子
    relations = []
    for p in people:
        pid = "he-2024-" + p["id"]
        for c in p.get("children", []):
            relations.append({
                "from": pid, "to": "he-2024-" + c["id"],
                "type": "father", "genealogy_id": "he-2024"
            })
            relations.append({
                "from": "he-2024-" + c["id"], "to": pid,
                "type": "son", "genealogy_id": "he-2024"
            })
        if p.get("spouse"):
            relations.append({
                "from": pid, "to": None, "type": "spouse",
                "target_name": p["spouse"].replace("配", ""),
                "genealogy_id": "he-2024"
            })
    for g in genealogies:
        if g["id"] == "he-2024":
            continue
        a, b = f"{g['id']}-p0001", f"{g['id']}-p0002"
        relations.append({"from": a, "to": b, "type": "father", "genealogy_id": g["id"]})
        relations.append({"from": b, "to": a, "type": "son", "genealogy_id": g["id"]})
    write_json("relations.json", relations)

    # 来源
    sources = []
    for person in persons:
        if person["genealogy_id"] == "he-2024":
            sources.append({
                "id": "src-" + person["id"], "person_id": person["id"],
                "vol": "卷三", "page": "十二", "quote": "世系分图，右起第三行"
            })
        else:
            sources.append({
                "id": "src-" + person["id"], "person_id": person["id"],
                "vol": "卷一", "page": "一", "quote": "据旧谱转录"
            })
    write_json("sources.json", sources)

    # 图片与影像：按名字生成模板 SVG
    media = []

    def add_media(person, kind, caption, filename, src=None, suffix="", poster=None):
        if src is None:
            src = f"assets/photos/{filename}" if kind in ("family", "page", "video") else f"assets/avatars/{filename}"
        item = {
            "id": "media-" + person["id"] + "-" + kind + suffix,
            "person_id": person["id"], "type": kind,
            "caption": caption, "src": src, "status": "published"
        }
        if poster:
            item["poster"] = poster
        media.append(item)

    # 真人 demo：一男一女，AI 照片 + ffmpeg 假视频 + 封面图
    demo_real = {
        "wang-2024-p0002": ("男版演示 · 帅哥", "demo-male", "demo-male.mp4", "demo-male-cover.jpg", "male"),
        "wang-2024-p0001": ("女版演示 · 美女", "demo-female", "demo-female.mp4", "demo-female-cover.jpg", "female"),
    }
    for pid, (caption, base, mp4, cover, gender) in demo_real.items():
        p = next(p for p in persons if p["id"] == pid)
        add_media(p, "portrait", caption + " · 肖像", "", f"assets/media/{base}.png")
        add_media(p, "video", caption + " · 影像", "", f"assets/media/{mp4}",
                  poster=f"assets/media/{cover}")

    hero = next(p for p in persons if p["id"] == "he-2024-p0009")
    # 真实演示素材：AI 生成的老照片与照片合成的短片，保留不删
    add_media(hero, "portrait", "何廷芳肖像 · 约 1880 年", "", "assets/media/portrait.png")
    add_media(hero, "family", "何家渡家族合影 · 约 1890 年", "", "assets/media/family.png")
    add_media(hero, "page", "族谱卷四 · 人物传记页", "", "assets/media/genealogy-page.png")
    add_media(hero, "video", "家族影像（示意短片）", "", "assets/media/family-story.mp4",
              poster="assets/media/family.png")
    # 模板图同样保留，供对照「模板 + 名字 + 颜色」的画法
    add_media(hero, "portrait", "何廷芳肖像 · 模板图", "he-2024-p0009-portrait.svg", None, "-tpl")
    add_media(hero, "family", "何家渡家族合影 · 模板图", "he-2024-p0009-family.svg", None, "-tpl")
    add_media(hero, "page", "族谱卷四 · 人物传记页 · 模板图", "he-2024-p0009-page.svg", None, "-tpl")
    add_media(hero, "video", "家族影像 · 模板图", "he-2024-p0009-video.svg", None, "-tpl",
              poster="assets/photos/he-2024-p0009-video.svg")

    for person in persons:
        if person["id"] == "he-2024-p0009" or person["id"] in demo_real:
            continue
        gender = person.get("gender", "male")
        add_media(person, "portrait", f"{person['name']} · 模板头像", person["id"] + "-portrait.svg")
        add_media(person, "family", f"{person['name']}家族合影 · 示意", person["id"] + "-family.svg")
        add_media(person, "page", f"{person['name']} · 谱页示意", person["id"] + "-page.svg")
    for g in genealogies:
        if g["id"] == "he-2024":
            continue
        fake = {"id": g["id"], "name": g["name"]}
        add_media(fake, "page", g["name"] + " · 书页示意", g["id"] + "-page.svg")
    write_json("media.json", media)

    # 自传
    memoirs = [{
        "id": "memoir-he-2024-p0009",
        "person_id": "he-2024-p0009",
        "text": "我名廷芳，字兰谷。少时家贫，父亲绳武公命我从塾师读，晨昏定省之外，手不释卷。"
                "二十岁后家中事务渐繁，我便替父亲料理族中往来文书，科举也就此搁下。"
                "光绪七年修谱，我参与校对卷二、卷三。逐字核对生卒、婚配、迁移，常有为一字争半日的时候。"
                "一生无甚功名，只盼两个儿子守本分、读点书，不要把何家渡这一支断在我手上。",
        "note": "据族中口传整理，非原稿"
    }]
    for person in persons:
        if person["id"] == "he-2024-p0009":
            continue
        memoirs.append({
            "id": "memoir-" + person["id"],
            "person_id": person["id"],
            "text": f"余年少时读于乡塾，长而务农，闲时帮族中写契据、记祭田。"
                    f"一生所望，不过子孙守本分、族谱不断而已。—— {person['name']} 自述（模板）",
            "note": "模板文字"
        })
    write_json("memoirs.json", memoirs)

    # 他人评价
    evaluations = [
        {"id": "eval-1", "person_id": "he-2024-p0009", "author": "何绍庭", "relation": "长子",
         "text": "父亲管族里的事，从不说自己累。修谱那年冬天，他夜里就着油灯核稿，眼睛熬红了也不肯歇。", "source": "口述，1998 年整理"},
        {"id": "eval-2", "person_id": "he-2024-p0009", "author": "何廷玉", "relation": "弟",
         "text": "兄长性子温，却有几分执拗。谱上一个生卒年对不上，他能翻遍旧契去找。", "source": "族谱附记"},
        {"id": "eval-3", "person_id": "he-2024-p0009", "author": "何承业", "relation": "族中长辈",
         "text": "兰谷办事公道。村里两家争地界，都愿意请他写个字据，他写完了还要念给两边听。", "source": "族人口传"},
    ]
    for person in persons:
        if person["id"] == "he-2024-p0009":
            continue
        evaluations.append({
            "id": "eval-" + person["id"], "person_id": person["id"],
            "author": pick(person["id"], GIVEN), "relation": pick(person["id"], ["族人", "邻人", "后裔"]),
            "text": f"{person['name']}为人厚道，族中修谱、祭扫都肯出力，字迹也端正。", "source": "模板文字"
        })
    write_json("evaluations.json", evaluations)

    # 用户与权限示例
    users = [
        {"id": "u-he-a", "name": "何家渡认领人", "role": "branch_owner", "claimed_branch": "何家渡股", "status": "active"},
        {"id": "u-editor", "name": "录入员", "role": "editor", "claimed_branch": None, "status": "active"},
        {"id": "u-reviewer", "name": "审核员", "role": "reviewer", "claimed_branch": None, "status": "active"},
        {"id": "u-guest", "name": "访客", "role": "guest", "claimed_branch": None, "status": "active"},
    ]
    write_json("users.json", users)

    # 生成头像与图片：按人物性别选男版/女版配色
    demo_real_ids = {"wang-2024-p0002", "wang-2024-p0001"}
    for person in persons:
        gender = person.get("gender", "male")
        make_avatar(person["name"], AVATARS / (person["id"] + "-portrait.svg"), gender)
        if person["id"] == "he-2024-p0009" or person["id"] in demo_real_ids:
            continue
        make_photo(person["name"], "family", person["name"] + "家族合影 · 示意",
                   PHOTOS / (person["id"] + "-family.svg"), gender)
        make_photo(person["name"], "page", person["name"] + " · 谱页示意",
                   PHOTOS / (person["id"] + "-page.svg"), gender)
    make_photo("何廷芳", "portrait", "何廷芳肖像 · 约 1880 年", PHOTOS / "he-2024-p0009-portrait.svg")
    make_photo("何廷芳", "family", "何家渡家族合影 · 约 1890 年", PHOTOS / "he-2024-p0009-family.svg")
    make_photo("何廷芳", "page", "族谱卷四 · 人物传记页", PHOTOS / "he-2024-p0009-page.svg")
    make_photo("何廷芳", "video", "家族影像（示意短片）", PHOTOS / "he-2024-p0009-video.svg")
    for g in genealogies:
        if g["id"] == "he-2024":
            continue
        make_photo(g["name"][:4], "page", g["name"] + " · 书页示意", PHOTOS / (g["id"] + "-page.svg"))

    manifest = {
        "generated_by": "tools/generate_demo_data.py",
        "note": "全部数据虚构；头像与图片为名字+颜色模板生成的 SVG",
        "counts": {
            "surnames": len(surnames), "genealogies": len(genealogies),
            "persons": len(persons), "relations": len(relations),
            "sources": len(sources), "media": len(media),
            "memoirs": len(memoirs), "evaluations": len(evaluations),
            "users": len(users),
            "avatar_svg": len(list(AVATARS.glob("*.svg"))),
            "photo_svg": len(list(PHOTOS.glob("*.svg"))),
        },
    }
    write_json("manifest.json", manifest)
    size = build_bundle()
    print(json.dumps(manifest["counts"], ensure_ascii=False, indent=2))
    print("bundle.js: %.1f KB" % (size / 1024))


if __name__ == "__main__":
    main()
