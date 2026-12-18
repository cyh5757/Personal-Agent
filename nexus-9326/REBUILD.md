# Windows x64 엔진 재구성

이 문서는 배포본을 다시 만드는 개발자를 위한 기록입니다. 일반 사용자는 압축을 모두 풀고 동봉된 실행 파일을 엽니다.

## 구성

- [Python Software Foundation의 CPython 3.11.9 Windows embeddable package (64-bit)](https://www.python.org/downloads/release/python-3119/)를 사용했습니다. [공식 배포 안내](https://docs.python.org/3.11/using/windows.html#the-embeddable-package)에 따라 외부 라이브러리를 애플리케이션과 함께 배포합니다.
- 빌드에는 Windows x64, CPython 3.11, pip 26.2.1을 사용했습니다. `requirements.txt`의 6개 고정 패키지와 그 의존성을 포함해 공개 PyPI 휠 62개를 설치했습니다. `engine/windows-wheels.lock`에 파일별 버전과 SHA-256을 기록했습니다.
- CPython 라이선스는 `engine/LICENSE.txt`에 있습니다. 각 패키지의 라이선스 및 고지는 `engine/packages/*.dist-info/` 아래에 보존했습니다. PDFium 관련 고지는 `pypdfium2-5.15.2.dist-info/licenses/BUILD_LICENSES/`에 있습니다.

## 다시 만들기

새 작업 폴더에 `windows-wheels.lock`을 복사합니다. 다음 PowerShell 명령은 빌드용 Python 3.11 x64와 새 작업 폴더에서 실행합니다.

```powershell
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath engine) { throw 'Choose a new directory.' }
Invoke-WebRequest -Uri https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip -OutFile runtime.zip
if ((Get-FileHash -LiteralPath runtime.zip -Algorithm SHA256).Hash -ne '009D6BF7E3B2DDCA3D784FA09F90FE54336D5B60F0E0F305C37F400BF83CFD3B') { throw 'Unexpected archive' }
Expand-Archive -LiteralPath runtime.zip -DestinationPath engine
foreach ($item in @('engine/python.exe','engine/pythonw.exe','engine/python311.dll')) {
    $signature = Get-AuthenticodeSignature -FilePath $item
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'CN=Python Software Foundation,') { throw 'Check signature' }
}
Set-Content -LiteralPath engine/python311._pth -Value @('python311.zip','.','packages','..') -Encoding ascii
Copy-Item -LiteralPath windows-wheels.lock -Destination engine
python -I -m pip --isolated --disable-pip-version-check install --index-url https://pypi.org/simple --no-input --no-cache-dir --ignore-installed --only-binary=:all: --no-compile --require-hashes --target engine/packages -r windows-wheels.lock
if ($LASTEXITCODE) { throw 'Wheel installation failed' }
```

패키지에 포함된 콘솔 명령어 실행기는 빌드 PC의 Python 경로를 참조합니다. 배포 목록에서 `engine/packages/bin/`을 제외하고, 각 `*.dist-info/RECORD`에서 `../../bin/`으로 시작하는 행도 제외합니다. 나머지 파일의 해시를 RECORD와 대조합니다. 빌드용 Python 환경, 캐시, 실행 기록 및 API 키는 배포하지 않습니다.

앱의 `nexus_resume/` 디렉터리는 `engine/`과 같은 수준에 둡니다. 시작 프로그램은 동봉된 `engine/python.exe`를 콘솔 창 없이 실행합니다. `python311._pth`의 상대 경로만으로 표준 라이브러리, 패키지와 앱을 찾습니다. `python311.zip`은 CPython 배포본에 포함된 표준 라이브러리입니다.

다음 명령으로 앱과 의존성의 로딩을 확인합니다. 네트워크 호출이나 키는 필요하지 않습니다.

```powershell
.\engine\python.exe -I -B -X utf8 -c "import deepagents, langchain_openai, langgraph, pypdf, pypdfium2, certifi, sqlite3, ssl, nexus_resume.wiki_web"
```

## Windows 시작 프로그램

배포 폴더 아래 `tools/StartNexus.cs`를 두고 .NET Framework 4.x 64비트 컴파일러로 빌드합니다. 직접 만든 시작 프로그램에는 별도 코드 서명이 없습니다. 위의 Python 공식 서명 확인은 동봉된 Python 실행 파일과 DLL에 적용됩니다.

```powershell
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /platform:x64 /optimize+ /debug- /codepage:65001 /reference:System.Drawing.dll /reference:System.Windows.Forms.dll '/out:Start NEXUS.exe' tools\StartNexus.cs
if ($LASTEXITCODE) { throw 'Launcher build failed' }
$test = Start-Process -FilePath '.\Start NEXUS.exe' -ArgumentList '--self-test' -WindowStyle Hidden -PassThru -Wait
if ($test.ExitCode) { throw "Self-test failed ($($test.ExitCode))" }
```

시작 프로그램은 `-I -B -X utf8 -m nexus_resume.wiki_web --desktop`으로 로컬 서버를 실행합니다. API 키, 프록시와 추적 설정을 자식 프로세스에 상속하지 않습니다. 같은 폴더에서 중복 실행하면 이미 실행 중인 연구실을 엽니다. 서버에 연구가 진행 중이면 종료를 확인한 뒤 표준 입력을 닫습니다.

자가 검사는 브라우저를 열지 않고 로컬 서버의 `/api/config`와 `/`를 요청하고 종료까지 확인합니다. 성공 시 종료 코드는 0입니다. 자가 검사 중 생성된 `.local/`은 배포 대상에서 제외합니다.
