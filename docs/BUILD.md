# 빌드 방법

글꼴 파일과 원본 디스크, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows 기준)

## 준비
폴더 하나를 만들고 모든 명령을 그 폴더에서 실행합니다.
- Python 3.12 이상, `pip install pillow numpy`
- 원본 `Jikkyou Powerful Pro Yakyuu '95 (Japan) (Rev 1).bin` (README의 해시와 일치)
- `tools/` — 이 저장소의 `tools`. 그 안에 `Galmuri7.ttf`, `Galmuri9.ttf`, `Galmuri11.ttf`, `Galmuri11-Bold.ttf`, `Galmuri11-Condensed.ttf`, `Galmuri14.ttf`
- 폴더 맨 위 — 나눔스퀘어 네오 `NanumSquareNeo-*.ttf`
- 빈 폴더 `work/`
- (화면 검사용) Beetle PSX 계열 libretro 코어. 위치는 환경변수 `CORE`로 지정

## 순서
1. `python tools/ext.py` → 원본에서 필요한 파일을 `work/f/`로 추출합니다.
2. `python tools/build.py` → `Jikkyou Powerful Pro Yakyuu '95 (Korean).bin`와 `.cue`가 생깁니다. 처음에는 그림을 다시 압축하느라 1분쯤 걸립니다.
3. 차분 파일: `xdelta3 -e -0 -S none -f -s "Jikkyou Powerful Pro Yakyuu '95 (Japan) (Rev 1).bin" "Jikkyou Powerful Pro Yakyuu '95 (Korean).bin" Jikkyou_Powerful_Pro_Yakyuu_95_PS1_KO_v1.0.xdelta`

글꼴이나 Pillow 판이 다르면 글자 모양이 조금 달라져 MD5가 다를 수 있습니다.

## 파일
- `text.py` — BIOS 글꼴로 나오던 문구와 새 한글 글꼴, `roster.py` — 선수 이름
- `gfx1.py`, `gfx2.py`, `gfx3.py`, `gfx4.py` — 그림 글자, 타이틀 자막, 구장 광고판, `draw.py` — 글자 그리기
- `res.py`, `cdecc.py`, `isow.py`, `iso.py` — 압축 해제·압축, 디스크 읽기와 쓰기, 오류 정정 부호
- `host.py`, `boot.py`, `emu.py`, `z.py`, `watch.py`, `bot.py`, `scen.py`, `force2.py` — 화면 없는 에뮬레이터 조작과 자동 진행
- `shot.py` — 화면 저장
- `covlib.py`, `left.py` — 고친 그림 글자가 실제로 화면에 그려졌는지 세는 검사
