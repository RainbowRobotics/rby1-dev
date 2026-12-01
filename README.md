# RB-Y1 웹 매뉴얼 개발 가이드

RB-Y1 웹 매뉴얼(https://rainbowrobotics.github.io/rby1-dev/)의 소스입니다.
회사의 다른 제품 매뉴얼(협동로봇, RBQ, RB-S100)과 같은 **VitePress** 사이트이며,
Python·C++ API 레퍼런스는 rby1-sdk에서 **Sphinx**로 생성해 Markdown으로 넣습니다.

## 구조

| 경로 | 내용 |
| ---- | ---- |
| `manual/` | VitePress 사이트. 매뉴얼 페이지(`*.md`), 설정(`.vitepress/config.mts`), 테마, 이미지(`public/`) |
| `manual/scripts/generate_reference.py` | 빌드 때 생성되는 페이지: Python/C++ API, proto 페이지, 관절 범위·속도 표, Doxygen HTML |
| `manual/scripts/check_links.py` | 빌드 결과의 페이지 간 링크와 `#앵커`를 검사(CI에서 실행) |
| `manual/scripts/check_assets.py`, `check_content.py` | 이미지·영상 크기와 메타데이터, alt, 사이트 크기 / 한글, 관절 이름, 금지 문구 검사(CI에서 실행) |
| `doc/assets/` | 원본 deck에서 가져온 이미지·영상 목록(`selection.yml`)과 번역 용어집(`terms.yml`) |
| `doc/source/` | API 생성 원본: Sphinx 소스(`sdk/python`, `sdk/cpp`의 `.rst`)와 proto 페이지 생성 결과(`sdk/protos/generated`) |
| `doc/scripts/` | 관절 표 생성기, proto 페이지 생성기, 배포 스크립트(`publish_site.py`), deck 미디어 추출·변환(`extract_deck_media.py`, `build_assets.py`) |
| `external/rby1-sdk` | API를 생성하는 SDK 서브모듈. 태그로 고정(현재 v0.10.2) |
| `.github/workflows/docs.yml` | 모든 push/PR에서 빌드와 링크 검사. 라이브 배포는 dev에서 수동 실행할 때만 |

작업 브랜치는 `dev`입니다. 저장소의 옛 `main`(VitePress 소스, 2025)과 `gh-pages`(옛 빌드)는 더 쓰지 않습니다.

## 빌드

필요: Python 3.10 이상, [uv](https://docs.astral.sh/uv/), Node.js 22, Docker(Doxygen), git.

```bash
git clone -b dev --recurse-submodules https://github.com/RainbowRobotics/rby1-dev.git
cd rby1-dev
uv sync && source .venv/bin/activate
make -C doc html PYTHON=python                 # 결과: manual/.vitepress/dist
python manual/scripts/check_links.py manual/.vitepress/dist /rby1-dev/
```

매뉴얼 페이지만 고칠 때는 생성 단계를 한 번 실행한 뒤 개발 서버를 씁니다.

```bash
make -C doc reference PYTHON=python            # SDK 휠 설치, Doxygen, API·proto·관절 표 생성
cd manual && npm ci && npx vitepress dev       # http://localhost:5173/rby1-dev/
```

## 페이지 추가·수정

- 페이지는 `manual/` 아래 Markdown 파일입니다. URL은 파일 경로와 같습니다(`hardware/overview.md` → `/hardware/overview.html`).
- 사이드바와 상단 메뉴는 `manual/.vitepress/config.mts`에서 관리합니다. 새 페이지는 해당 섹션 사이드바에 추가합니다.
- 경고 상자는 `::: warning` … `:::`, 이미지는 `manual/public/images/`에 두고 `![설명](/images/...)`로 씁니다.
- 매뉴얼은 영어로만 유지합니다.
- 페이지를 옮기거나 합칠 때는 옛 파일을 지우지 말고, 새 위치로 안내하는 짧은 페이지로 남깁니다(frontmatter `search: false`, `sidebar: false`). 외부에서 그 URL로 들어오는 링크가 깨지지 않게 하기 위해서입니다.

### 생성되는 페이지는 원본을 고칩니다

| 사이트 경로 | 고칠 곳 |
| ----------- | ------- |
| `manual/sdk/python/generated/*` (클래스 페이지) | rby1-sdk의 Python 바인딩 docstring (`python/*.cpp`) |
| `manual/sdk/python/*/index`, `manual/sdk/cpp/**` | `doc/source/sdk/python`, `doc/source/sdk/cpp`의 `.rst`. C++ 선언 설명은 rby1-sdk 헤더의 Doxygen 주석 |
| `manual/sdk/protos/generated/*` | 메시지 설명·경고: `doc/source/sdk/protos/command_descriptions.json`, 형식: `doc/scripts/generate_proto_type_pages.py` |
| `manual/hardware/generated/*` | rby1-sdk의 URDF (`models/*/urdf`) |

이 폴더들은 git에 없고 빌드할 때마다 다시 만들어집니다.

## 문서 자산 추가

교육·정비 deck(.pptx, .pdf)의 사진과 영상은 원본을 저장소에 넣지 않고, 고른 결과물만 작게 변환해 `manual/public/`에 넣습니다.
원본 deck은 외부에서 받은 파일이므로 아래 도구는 `python -I`로 실행하고, 추출 결과는 저장소 밖에 둡니다.

1. **추출**: deck의 슬라이드별 미디어를 작업 폴더로 꺼냅니다. 폴더마다 `contact.html`(슬라이드 문구와 썸네일)과 `manifest.json`(SHA256, 슬라이드별 미디어 크기·해상도)이 생깁니다.

   ```bash
   export RBY1_ASSET_WORK=~/rby1-manual-assets   # 저장소 밖(git 작업 트리 안이면 거부)
   python -I doc/scripts/extract_deck_media.py "<deck 폴더>/RBY1_Quick_Start_Guide.pptx" "<deck 폴더>/교육자료.pdf"
   ```

   deck마다 `<파일 이름>-pptx`, `<파일 이름>-pdf` 폴더가 생깁니다. PDF 페이지 렌더링에는 poppler-utils(`pdftoppm`, `pdfinfo`)가 필요합니다.

2. **선택**: `contact.html`을 보고 쓸 미디어를 `doc/assets/selection.yml`에 적습니다(deck 이름과 SHA256, 슬라이드, 미디어 이름, 종류, 출력 경로, crop·blur·번호 마커, 영어 alt 문장). 형식은 `doc/assets/selection.schema.json`과 파일 안의 예시를 봅니다.
   - 한국어 callout이 있는 사진은 번호 마커로 다시 표시하고 설명은 본문 단계에 씁니다. 얼굴, 사원증, 시리얼 라벨은 blur나 crop으로 지웁니다.
   - 출력 경로: `manual/public/images|videos/<섹션>/<페이지>/NN-<내용>.webp|.png|.mp4`
   - 번역 용어는 `doc/assets/terms.yml`을 따릅니다.

3. **변환**: 사진은 WebP(250 KB 이하), 스크린샷·선화는 8비트 PNG 또는 무손실 WebP(200 KB 이하), 영상은 720p H.264 MP4(20초, 4 MB 이하)와 poster로 만듭니다. 메타데이터(EXIF·GPS·XMP)는 지웁니다.

   ```bash
   uv run --group assets python -I doc/scripts/build_assets.py --src "<deck 폴더>"
   uv run --group assets python -I doc/scripts/build_assets.py --src "<deck 폴더>" --check   # 커밋된 결과와 비교
   ```

   `--src`(또는 `RBY1_DOCS_SRC`) 아래를 하위 폴더까지 찾아 이름과 SHA256이 맞는 deck을 씁니다.

4. **검사**: CI와 같은 검사를 실행합니다. 기존 위반은 `manual/scripts/asset_baseline.json`, `content_baseline.json`에 있고 새 위반만 실패합니다.

   ```bash
   uv run --group checks python manual/scripts/check_assets.py --strict-baseline [--dist manual/.vitepress/dist]
   uv run --group checks python manual/scripts/check_content.py --strict-baseline
   uv run --group checks python -I doc/scripts/build_assets.py --check   # deck 없이: 출력 파일이 있는지만 확인
   ```

   기존 위반을 고쳤거나 일부러 허용할 때만 `--write-baseline`으로 baseline을 다시 만들고, 그 diff를 함께 커밋합니다. CI는 `--strict-baseline`으로 실행하므로 고친 위반이 baseline에 남아 있어도 실패합니다. baseline에 있는 이미지·영상 파일을 바꾸면(SHA256이 달라지면) 새 위반으로 봅니다.

## SDK 버전 올리기

```bash
make -C doc html SDK_TAG=v0.11.0 PYTHON=python   # 서브모듈을 태그로 바꾸고 해당 휠로 API 생성
git add external/rby1-sdk && git commit
```

이후의 `make -C doc html`은 서브모듈의 현재 태그를 그대로 씁니다.

직접 쓴 페이지에는 이전 태그로 고정된 SDK 링크가 있습니다. 새 태그에서 내용이 맞는지 확인한 뒤 링크를 바꿉니다.

```bash
grep -rln 'blob/v0.10.2\|tree/v0.10.2' manual --include=*.md | grep -v generated
```

proto가 바뀐 경우에는 `make -C doc protoc-doc`(Docker, sudo 불필요)으로 proto 페이지를 다시 만들고, `doc/source/sdk/protos/generated`와 `manual/sdk/protos/index.md`를 커밋합니다.
설명·경고·단위 같은 추가 문구는 생성된 페이지가 아니라 `doc/source/sdk/protos/command_descriptions.json` 또는 `type_notes.json`에 씁니다.
CI는 같은 명령으로 다시 생성해 커밋본과 다르면 실패합니다.

## 배포와 버전

GitHub Actions의 **Docs** 워크플로를 dev 브랜치에서 수동 실행하고 `publish`를 체크하면 `new-gh-pages`의 사이트 루트가 이 빌드로 바뀝니다(`doc/scripts/publish_site.py`).

사이트에는 최신 버전 하나만 둡니다. 한 빌드가 약 360 MB라 GitHub Pages 한도(1 GB) 안에 여러 버전을 둘 수 없고,
VitePress 빌드는 경로(base)가 고정되어 하위 폴더로 옮길 수 없기 때문입니다. 이전 버전의 변경 내용은 각 저장소의 GitHub 릴리스에서 봅니다.
