# PlaywrightInstaller

**Playwright 설치 확인·설치** (UI 테스트 실행 전, [UiTestRunner](../runner/UiTestRunner.md) 4-1단계)

| 메서드 | 설명 |
|---|---|
| `checkPlaywright(oConfig)` | `LauncherEnvironment.isPlaywrightInstalled`(PLAYWRIGHT_PATH의 `node_modules/@playwright/test/package.json`)가 아니면 `installPackage`, 이어서 항상 `installBrowser` (이미 있으면 바로 끝남) |
| `installPackage(oConfig)` | PLAYWRIGHT_PATH에 package.json이 없으면 만들고 `npm.cmd install --save-dev --no-audit --no-fund @playwright/test`. 실패면 RuntimeError(출력 포함) |
| `installBrowser(oConfig)` | `node cli.js install chromium`. 실패면 RuntimeError |
| `getNodeExePath(oConfig)` | `NODEJS_PATH\node.exe`, 없으면 PATH의 `node`, 둘 다 없으면 ValueError |
| `getNpmCmdPath(oConfig)` | node.exe와 같은 폴더의 `npm.cmd` (없으면 ValueError) |
| `getCliPath(oConfig)` | `PLAYWRIGHT_PATH/node_modules/@playwright/test/cli.js` |
| `makePackageJson(strDir)` | `{"name": "ktopia-playwright", "private": true}` |
| `runCommand(lstCommand, strDir)` | 콘솔 창 없이 실행(30분 제한), 출력은 로그 |

소스: [src/main/engine/PlaywrightInstaller.py](../../../src/main/engine/PlaywrightInstaller.py)
