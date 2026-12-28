# One-click installer for Deadlock Yamato -> Yuta Okkotsu (乙骨忧太 + 里香) Mod
$ErrorActionPreference = 'Stop'

$DeadlockCitadel = 'C:\Steam\steamapps\common\Deadlock\game\citadel'
$AddonsDir = Join-Path $DeadlockCitadel 'addons'
$GameInfo = Join-Path $DeadlockCitadel 'gameinfo.gi'
$GameInfoBak = Join-Path $DeadlockCitadel 'gameinfo.gi.orig_backup'
$ModVpkSrc = 'F:\ai死锁\dist\pak01_dir.vpk'
$ModVpkDst = Join-Path $AddonsDir 'pak01_dir.vpk'

if (-not (Test-Path $ModVpkSrc)) {
    throw "找不到编译好的 Mod 文件: $ModVpkSrc"
}
if (-not (Test-Path $GameInfo)) {
    throw "找不到 Deadlock 的 gameinfo.gi: $GameInfo"
}

# 1. Create addons folder & copy VPK
New-Item -ItemType Directory -Force $AddonsDir | Out-Null
Copy-Item -Path $ModVpkSrc -Destination $ModVpkDst -Force
Write-Host "[1/2] 已安装 Mod VPK -> $ModVpkDst" -ForegroundColor Green

# 2. Backup & patch gameinfo.gi if not already patched
if (-not (Test-Path $GameInfoBak)) {
    Copy-Item -Path $GameInfo -Destination $GameInfoBak -Force
    Write-Host "[备份] 已备份原始 gameinfo.gi -> $GameInfoBak" -ForegroundColor Cyan
}

$content = Get-Content -Path $GameInfo -Raw -Encoding UTF8
if ($content -notmatch 'citadel/addons') {
    $pattern = '(?m)^(\s*)Game\s+citadel\r?\n(\s*)Game\s+core'
    $replacement = "`$1Mod`t`t`t`t`tcitadel`r`n`$1Write`t`t`t`tcitadel`r`n`$1Game`t`t`t`tcitadel/addons`r`n`$1Game`t`t`t`tcitadel`r`n`$2Mod`t`t`t`t`tcore`r`n`$2Write`t`t`t`tcore`r`n`$2Game`t`t`t`tcore"
    $patched = [regex]::Replace($content, $pattern, $replacement, 1)
    if ($patched -eq $content) {
        throw "未能匹配 gameinfo.gi 的 SearchPaths 区块，请手动检查 $GameInfo"
    }
    [System.IO.File]::WriteAllText($GameInfo, $patched, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "[2/2] 已自动为 gameinfo.gi 开启 citadel/addons 加载支持！" -ForegroundColor Green
} else {
    Write-Host "[2/2] gameinfo.gi 已支持 citadel/addons，无需重复修改。" -ForegroundColor Yellow
}

Write-Host "`n安装完成！现在打开 Deadlock -> 英雄沙盒(Hero Sandbox) 选【大和 Yamato】即可体验乙骨忧太 & 里香附体！" -ForegroundColor Magenta
