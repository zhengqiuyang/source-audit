# -*- coding: utf-8 -*-
"""从 markdown 稿件抽取引用链接及其上下文段落。

用法: python -I extract_claims.py <稿件路径>
      python -I extract_claims.py --selftest
输出: JSON 到 stdout，每条含 url / link_text / context(所在段落)
"""
import json
import re
import sys

# 裸 URL：排除空白与各种右括号、中文顿逗句分号
BARE_URL = re.compile("https?://[^\\s)\\]}，。；]+")


def find_md_links(para):
    """markdown 链接 [text](url)：括号配对解析，返回 [(text, url, url_start, url_end)]。

    不用手写正则——右括号转义类容易多打/少打一个字符导致整个类提前闭合。
    """
    out = []
    i = 0
    while True:
        start = para.find("[", i)
        if start < 0:
            break
        mid = para.find("](", start + 1)
        if mid < 0:
            break
        end = para.find(")", mid + 2)
        if end < 0:
            break
        url = para[mid + 2 : end]
        if url.startswith("http"):
            out.append((para[start + 1 : mid], url, mid + 2, end))
        i = end + 1
    return out


def extract(text):
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    items, seen = [], set()

    def add(url, link_text, para):
        key = (url, para[:40])
        if key in seen:
            return
        seen.add(key)
        items.append({"url": url, "link_text": link_text, "context": para})

    for para in paragraphs:
        md = find_md_links(para)
        md_spans = [(s, e) for _, _, s, e in md]
        for link_text, url, _, _ in md:
            add(url, link_text, para)
        for m in BARE_URL.finditer(para):
            if any(s <= m.start() < e for s, e in md_spans):
                continue
            add(m.group(0).rstrip(".,;、。"), "", para)
    return items


_SELFTEST_CASES = [
    # (输入文本, 期望抽到的 URL 数)
    ("开源地址：https://github.com/WoYun520/gif-factory", 1),
    ("见 [README](https://github.com/x/y) 说明", 1),
    ("把开源项目的地址丢给 Claude Code 安装 cinecode。", 0),
    ("组合情况 [官网](https://a.com) 和裸链接 https://b.com/path", 2),
]


def selftest():
    ok = True
    for text, expect in _SELFTEST_CASES:
        got = len(extract(text))
        status = "PASS" if got == expect else "FAIL"
        if got != expect:
            ok = False
        print(f"{status}: 期望 {expect} 条，实得 {got} 条  <- {text[:36]}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


def main():
    args = sys.argv[1:]
    out_path = None
    if "-o" in args:
        i = args.index("-o")
        if i + 1 >= len(args):
            print("用法: python -I extract_claims.py <稿件路径> -o <输出路径>", file=sys.stderr)
            sys.exit(2)
        out_path = args[i + 1]
        del args[i : i + 2]
    if len(args) != 1:
        print("用法: python -I extract_claims.py <稿件路径> [-o 输出路径]", file=sys.stderr)
        sys.exit(2)
    path = args[0]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    items = extract(text)
    payload = json.dumps(
        {"source": path, "link_count": len(items), "links": items},
        ensure_ascii=False,
        indent=2,
    )
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(payload)
        print(f"OK: {len(items)} links -> {out_path}")
    else:
        print(payload)


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        selftest()
    else:
        main()
