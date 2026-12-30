# Windows에서 쓰기

원본 [juliuschun/blockout-studio](https://github.com/juliuschun/blockout-studio)는 Mac에서 만들고 쓰는 도구입니다. 이 저장소는 WSL과 관리자 권한 없이 Windows에서 바로 켜지도록 고친 비공식 판입니다. 화면과 예제 작품은 그대로입니다.

## 준비물

| 준비물 | 쓰는 곳 | 설치 (PowerShell에 입력) |
|---|---|---|
| Python 3.9 이상 | 꼭 필요 | `winget install Python.Python.3.13` |
| Chrome이나 Edge | 꼭 필요 | |
| FFmpeg | MP4 내보내기, 소리와 영상 넣기 | `winget install Gyan.FFmpeg` |
| Claude Code | 말로 장면 고치기 | `irm https://claude.ai/install.ps1 \| iex` 다음에 `claude auth login` |

Python은 [python.org](https://www.python.org/downloads/)에서 받아도 됩니다. 설치 첫 화면의 "Add python.exe to PATH"를 켜세요. 설치한 뒤에는 열려 있던 창을 닫고 새로 여세요.

## 켜고 끄기

1. 저장소의 **Code > Download ZIP**으로 받아 압축을 풉니다. 압축 파일 안에서 바로 누르면 켜지지 않습니다.
2. 풀린 폴더의 `Start-Windows.bat`을 두 번 누릅니다. 처음에 Windows 경고 창이 뜨면 **추가 정보 > 실행**을 누릅니다.
3. 검은 창에 빠진 준비물이 나오고 브라우저가 열립니다. 열리지 않으면 주소창에 `http://127.0.0.1:8771`을 넣으세요.
4. 쓰는 동안 검은 창을 그대로 둡니다. 그 창을 닫으면 스튜디오도 꺼집니다.

터미널에서는 `.\studio.cmd`로 켜고 `.\setup.cmd`로 준비물을 점검합니다. 어느 쪽도 스스로 설치하지 않습니다.

"스마트 앱 컨트롤"이 켜진 Windows 11은 인터넷에서 받은 bat 파일을 막을 수 있습니다. 그때는 ZIP 대신 `git clone`으로 받거나, 압축을 풀기 전에 ZIP 파일의 **속성 > 차단 해제**를 켜세요.

## AI 연결

왼쪽 아래 **AI 연결**에서 Claude나 ChatGPT 하나만 연결하면 됩니다.

설치하기가 받는 것은 Claude Code와 Codex입니다. Claude 데스크톱 앱, ChatGPT 앱과는 다른 프로그램이라 앱이 이미 있어도 따로 설치해야 합니다.

### ChatGPT 연결

두 방법 중 하나만 하면 됩니다.

**방법 1. 설치하기 단추:** AI 연결 창의 ChatGPT에서 **설치하기**를 누릅니다.

**방법 2. PowerShell:** 시작 메뉴에서 PowerShell을 엽니다. **관리자 권한으로 열지 않습니다.** 창 제목이 "관리자:"로 시작하면 닫고 그냥 다시 엽니다. 아래 두 명령 중 하나를 붙여 넣고, 끝나면 AI 연결 창에서 **다시 확인**을 누릅니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://chatgpt.com/codex/install.ps1 | iex"
```

```powershell
irm https://chatgpt.com/codex/install.ps1 | iex
```

아래의 짧은 명령에서 `'OSArchitecture' 속성을 찾을 수 없습니다`라는 오류가 나면 위의 긴 명령을 쓰세요. 둘 다 안 되면 `winget install -e --id OpenAI.Codex`로도 설치됩니다.

설치한 뒤에는 어느 방법이든 AI 연결 창에서 **ChatGPT로 로그인**을 누릅니다.

### Claude 연결

AI 연결 창의 Claude에서 **설치하기**를 누르거나, 관리자 권한 없이 연 PowerShell에 아래 명령을 붙여 넣고 **다시 확인**을 누릅니다. 그다음 **Claude 계정으로 로그인**을 누릅니다.

```powershell
irm https://claude.ai/install.ps1 | iex
```

## 새 판으로 바꾸기

1. 스튜디오의 검은 창을 닫습니다. 켜 둔 채로는 옛 판이 계속 보입니다.
2. ZIP을 새로 받아 새 폴더에 풉니다. `git clone`으로 받았다면 그 폴더에서 `git pull`을 하면 됩니다.
3. 옛 폴더에서 만든 작품이 있으면 `films` 안의 그 작품 폴더를 새 폴더의 `films`로 복사합니다.
4. 새 폴더의 `Start-Windows.bat`을 켭니다. 검은 창 첫 줄에 `판 5`처럼 어느 판인지 나옵니다.

## 무엇이 바뀌었나

| 원본에서 막히던 곳 | 고친 것 |
|---|---|
| 켜는 파일이 Mac용 sh | `Start-Windows.bat`, `studio.cmd`, `setup.cmd` 추가. Python을 찾고, 없으면 설치 방법을 알려 줌 |
| Claude Code와 Codex 연결이 `/bin/sh`를 부름 | `.mcp.json`과 `.codex/config.toml`이 `bin/studio`를 부름. Windows는 `studio.cmd`, Mac은 원래의 `studio`가 켜짐 |
| AI 프로그램 찾기와 멈추기 | Windows의 설치 위치에서 찾고, 이름이 같은 Claude 데스크톱 앱은 건너뜀. 멈추면 딸린 프로그램까지 끔 |
| `AI 연결`의 설치 단추 | Windows용 공식 설치 파일(install.ps1)을 씀. 받지 못하면 이유와 직접 설치하는 명령을 보여 줌 |
| 열려 있는 파일을 바꾸지 못함 | 잠깐 기다렸다 다시 저장. 내보낸 영상을 재생 중이면 `이름-2.mp4`로 저장 |
| 두 번 켜면 같은 포트에 겹쳐 켜짐 | 이미 켜져 있으면 알려 주고, `Start-Windows.bat`은 화면만 다시 엶 |
| 한글 폴더와 한글 컴퓨터 이름 | 글자를 UTF-8로 다루고, 켤 때 컴퓨터 이름을 묻지 않음 |
| 내보낸 영상 주소, 폴더 열기, 안내 문구 | Windows에 맞춤 (`⌘Z`는 `Ctrl+Z`, Finder는 파일 탐색기) |

Windows에서만 쓰는 코드는 `server/windows.py`에 모았습니다. Mac과 리눅스에서는 원본과 같은 길로 켜집니다.

## Windows에서 아직 안 되는 것

- OpenAI 받아쓰기 키 저장 (Mac의 키체인을 씀)
- 컴퓨터 안에서 하는 받아쓰기 (`./setup --voice`)
- `app/`의 Mac 앱

## 확인한 것과 못 한 것

2026년 12월 30일 기준입니다.

GitHub이 빌려주는 진짜 Windows 컴퓨터(Windows Server 2025, Python 3.15)에서 확인했습니다.

- [x] `Start-Windows.bat`으로 켜기, 두 번 켰을 때 화면만 다시 열기, 고친 코드로 다시 켜기
- [x] PowerShell과 Git Bash에서 켜기, `setup`으로 준비물 점검하기, `winget`으로 FFmpeg 설치하기
- [x] '노을 코트' 열기, 편집본(컷 25개), 카메라 단추, 말로 부탁하기(가짜 Claude), 되돌리기, 소리가 든 MP4 내보내기
- [x] `AI 연결`의 단추로 Claude Code와 Codex 설치하기. 스튜디오를 켜 둔 채 PowerShell이나 `winget`으로 직접 설치해도 바로 알아봄
- [x] Codex의 `'OSArchitecture'` 오류가 나는 창에서 위의 명령으로 설치하기, 공식 설치가 멈췄을 때 설치 단추가 `winget`으로 넘어가기
- [x] 진짜 Claude Code가 스튜디오에 연결되기(로그인 전까지). 이름에 한글과 빈칸이 든 폴더에서도 연결됨
- [x] 자체 시험 61개 중 Windows에 해당하는 50개 통과

Python이 없을 때의 한국어 안내는 Wine(리눅스에서 Windows 프로그램을 돌려 주는 도구)으로 확인했습니다. 리눅스에서는 원본의 자체 시험이 고치기 전과 똑같이 모두 통과합니다.

개인 Windows PC 한 대에서 켜기, Claude 연결, 방법 2의 긴 명령으로 ChatGPT 연결까지 확인했습니다. 아직 확인하지 못한 것입니다.

- [ ] 로그인한 진짜 Claude Code와 Codex로 말로 고치기
- [ ] Codex에서 스튜디오 도구 부르기
- [ ] 한글 사용자 이름, OneDrive 안의 바탕화면
- [ ] Mac에서 다시 켜 보기

시험은 `.\setup.cmd --test`로 돌립니다. FFmpeg가 있어야 합니다. 화면까지 돌려 보는 시험은 `node tests/browser.mjs`입니다(Node 22 이상, Chrome, FFmpeg).

## 잘 안 될 때

검은 창의 글을 모두 복사하거나 화면을 찍고, `.\setup.cmd`의 결과와 함께 알려 주세요. 로그인 코드나 비밀번호는 넣지 마세요.
