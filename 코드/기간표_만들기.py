"""데이터가이드 엑셀 폴더를 읽어서 파일별 기간표(마크다운)를 만든다.

값은 하나도 옮기지 않고, 날짜 범위·항목 이름·코드 이름·채운 칸 비율만 적는다.
그래서 결과 파일(기간표.md)은 공개 저장소에 올려도 원본 데이터가 새지 않는다.

쓰는 법:
    python 코드/기간표_만들기.py "<데이터가이드 엑셀 폴더>" 한국_데이터가이드/기간표.md

엑셀 형식 (데이터가이드 달력기준 출력):
    0~13행  머리글 (7행 기간, 8행 코드, 9행 코드명, 12행 아이템명, 13행 집계주기)
    14행~   한 행 = 날짜, 한 열 = 코드 x 아이템
재무형(12~15, 17~21, 37~39)과 29번은 형식이 달라 행·열 수와 항목 이름만 적는다.
"""
import glob
import os
import re
import sys
from collections import OrderedDict

from python_calamine import CalamineWorkbook

작은파일_열수 = 60  # 열이 이보다 적으면 열(코드 x 아이템)마다 기간을 적는다


def 빈칸인가(x):
    return x is None or x == "" or (isinstance(x, str) and x.strip() == "")


def 날짜글(x):
    return str(x)[:10]


def 시계열형_요약(경로, 시트):
    머리 = []
    열첫 = {}
    열끝 = {}
    열개수 = {}
    행수 = 0
    첫날 = 끝날 = None
    채운칸 = 전체칸 = 0
    for i, r in enumerate(시트.iter_rows()):
        if i < 14:
            머리.append(r)
            continue
        if 빈칸인가(r[0]):
            continue
        날 = 날짜글(r[0])
        행수 += 1
        첫날 = 첫날 or 날
        끝날 = 날
        for j in range(1, len(r)):
            전체칸 += 1
            v = r[j]
            if 빈칸인가(v) or v == 0:
                continue
            채운칸 += 1
            열첫.setdefault(j, 날)
            열끝[j] = 날
            열개수[j] = 열개수.get(j, 0) + 1
    코드명 = 머리[9]
    아이템명 = 머리[12]
    주기 = str(머리[4][1]) if len(머리[4]) > 1 else ""
    집계 = str(머리[13][1]) if len(머리[13]) > 1 else ""
    열수 = max(len(코드명), len(아이템명)) - 1
    코드목록 = list(OrderedDict.fromkeys(str(x).strip() for x in 코드명[1:] if not 빈칸인가(x)))
    아이템목록 = list(OrderedDict.fromkeys(str(x).strip() for x in 아이템명[1:] if not 빈칸인가(x)))

    줄 = []
    줄.append(f"### {os.path.basename(경로)}\n")
    줄.append(f"- 출력주기 {주기} / 집계주기 {집계} / 날짜 {첫날} ~ {끝날} ({행수:,}행)")
    줄.append(f"- 열 {열수:,}개 = 코드 {len(코드목록):,}개 x 아이템 {len(아이템목록)}개, "
              f"값이 있는 칸 비율 {채운칸 / max(전체칸, 1):.1%} (0은 빈칸으로 셈)")

    # 아이템별 기간 (모든 코드를 합쳐서)
    아이템첫 = {}
    아이템끝 = {}
    for j in range(1, 열수 + 1):
        k = str(아이템명[j]).strip() if j < len(아이템명) else "?"
        if j in 열첫:
            아이템첫[k] = min(아이템첫.get(k, "9999"), 열첫[j])
            아이템끝[k] = max(아이템끝.get(k, "0000"), 열끝[j])

    if 열수 <= 작은파일_열수 and len(코드목록) > 1:
        줄.append("\n| 코드명 | 아이템 | 첫 값 | 마지막 값 | 값 있는 날 |")
        줄.append("|---|---|---|---|---|")
        for j in range(1, 열수 + 1):
            c = str(코드명[j]).strip() if j < len(코드명) else ""
            k = str(아이템명[j]).strip() if j < len(아이템명) else ""
            줄.append(f"| {c} | {k} | {열첫.get(j, '값 없음')} | {열끝.get(j, '')} | {열개수.get(j, 0):,} |")
    else:
        if len(코드목록) <= 12:
            줄.append(f"- 코드: {', '.join(코드목록)}")
        else:
            줄.append(f"- 코드 예: {', '.join(코드목록[:5])} … (총 {len(코드목록):,}개)")
        줄.append("\n| 아이템 | 첫 값 (가장 이른 코드) | 마지막 값 |")
        줄.append("|---|---|---|")
        for k in 아이템목록:
            줄.append(f"| {k} | {아이템첫.get(k, '값 없음')} | {아이템끝.get(k, '')} |")
    return "\n".join(줄) + "\n"


def 표형_요약(경로, 시트):
    행들 = 시트.to_python()
    # 머리글 줄 찾기: 첫 열이 비어 있지 않고 오른쪽에 글자가 많은 줄
    머리줄 = None
    for i, r in enumerate(행들[:15]):
        글자수 = sum(1 for x in r if isinstance(x, str) and x.strip())
        if 글자수 >= max(3, len(r) // 2):
            머리줄 = i
    머리줄 = 머리줄 if 머리줄 is not None else 9
    항목 = [str(x).strip() for x in 행들[머리줄] if not 빈칸인가(x)]
    자료행 = len(행들) - 머리줄 - 1
    줄 = [f"### {os.path.basename(경로)}\n",
          f"- 표 형식 (한 행 = 종목 또는 종목 x 결산기), 자료 {자료행:,}행 x 열 {len(항목)}개",
          f"- 열: {', '.join(항목)}"]
    return "\n".join(줄) + "\n"


def main():
    폴더, 출력 = sys.argv[1], sys.argv[2]
    파일들 = sorted(glob.glob(os.path.join(폴더, "[0-9][0-9]_*.xlsx")))
    조각 = ["# 데이터가이드 파일별 기간표\n",
            "`코드/기간표_만들기.py`가 엑셀을 읽어 자동으로 만든 표입니다. 값은 옮기지 않고 날짜와 이름만 적었습니다.",
            "0은 빈칸으로 셉니다(해외 지수 휴장일 등). 금리처럼 실제로 0인 값도 빈칸으로 세므로 주의하세요.\n"]
    for 경로 in 파일들:
        print("읽는 중:", os.path.basename(경로), flush=True)
        시트 = CalamineWorkbook.from_path(경로).get_sheet_by_index(0)
        첫줄들 = []
        for i, r in enumerate(시트.iter_rows()):
            첫줄들.append(r)
            if i >= 9:
                break
        시계열형 = len(첫줄들) > 8 and str(첫줄들[8][0]).strip() == "코드"
        시트 = CalamineWorkbook.from_path(경로).get_sheet_by_index(0)
        조각.append(시계열형_요약(경로, 시트) if 시계열형 else 표형_요약(경로, 시트))
    글 = "\n".join(조각)
    # GitHub 마크다운은 ~ 두 개 사이를 취소선으로 바꾸므로 \~ 로 적는다 (인라인 코드 안은 그대로)
    글 = "".join(c if c.startswith("`") else c.replace("~", "\\~")
                for c in re.split(r"(`[^`]*`)", 글))
    with open(출력, "w", encoding="utf-8") as f:
        f.write(글)
    print("완료:", 출력)


if __name__ == "__main__":
    main()
