# 출처·라이선스 고지

## 코드·문서·추출 데이터 — CC0 1.0

`README.md` · `demo-engine/*` · `svg2fruit.py` · `preview.html` · `fruit_vec.json` 은 CC0 1.0(퍼블릭 도메인 기증)입니다. 출처 표기 없이 자유롭게 쓰세요.

`fruit_vec.json` 은 아래 SVG들에서 기계적으로 추출한 좌표 수치입니다. **원본 SVG의 라이선스가 파생물에도 따라붙는지는 사용자가 판단해야 합니다** — 아래 원본 구분을 그대로 남겨둔 이유입니다.

## `svg/noto_*.svg` — Noto Emoji, Apache License 2.0

출처: [googlefonts/noto-emoji](https://github.com/googlefonts/noto-emoji)

해당 저장소 README의 라이선스 표기(2026-07 확인): 폰트 파일(`fonts/`)은 SIL Open Font License 1.1, **도구와 대부분의 이미지 리소스는 Apache License 2.0**. 이 저장소가 담고 있는 것은 이미지 리소스(SVG)입니다.

해당 파일:

```
svg/noto_apple.svg        svg/noto_cherry.svg      svg/noto_grape.svg
svg/noto_melon.svg        svg/noto_pear.svg        svg/noto_pineapple.svg
svg/noto_strawberry.svg   svg/noto_tangerine.svg   svg/noto_watermelon.svg
```

원본을 수정하지 않고 그대로 담았습니다. Apache License 2.0 전문 = [`svg/LICENSE-Apache-2.0.txt`](svg/LICENSE-Apache-2.0.txt). 재배포할 때는 상류 저장소의 LICENSE를 직접 확인하고 고지 의무(라이선스 사본·변경 고지)를 지키세요.

## `svg/own_*.svg` — 이 저장소가 직접 그린 것, CC0 1.0

```
svg/own_peach.svg            복숭아
svg/own_persimmon.svg        감
svg/own_watermelonwhole.svg  통수박
```

Noto Emoji에서 가져오지 않았습니다. 직접 만든 이유:

- **통수박** — 이모지 세트의 수박은 전부 잘린 조각(슬라이스)입니다. 수박게임 최종 티어에는 통과일 실루엣이 필요합니다.
- **감** — 유니코드 이모지에 없습니다.
- **복숭아** — Noto 복숭아는 `radialGradient` 채움이라, 그라디언트를 대표 stop색으로 근사하는 이 추출기에서는 잎의 초록이 바디로 번집니다. 평면 색으로 다시 그렸습니다.

파일명이 `noto_` 로 시작하지 않는 것은 의도적입니다. **Noto 저작물이 아닌 것에 Noto 이름을 붙이지 않습니다.**

## 게임 규칙·상표

과일을 합쳐 더 큰 과일을 만드는 이 장르는 상용 게임과 규칙이 같습니다. 이 저장소는 **공개된 규칙을 자기 구현으로 재현**하는 자료이며, 원작의 이름·로고·아트·사운드·음악은 포함하지 않고 사용하지도 않습니다. 여러분의 결과물에도 가져다 쓰지 마세요.
