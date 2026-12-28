# One-click uninstaller / restore original Deadlock gameinfo.gi
$ErrorActionPreference = 'Stop'

$DeadlockCitadel = 'C:\Steam\steamapps\common\Deadlock\game\citadel'
$ModVpkDst = Join-Path $DeadlockCitadel 'addons\pak01_dir.vpk'
$GameInfo = Join-Path $DeadlockCitadel 'gameinfo.gi'
$GameInfoBak = Join-Path $DeadlockCitadel 'gameinfo.gi.orig_backup'

if (Test-Path $ModVpkDst) {
    Remove-Item -Path $ModVpkDst -Force
    Write-Host "[1/2] 已移除 Mod 文件: $ModVpkDst" -ForegroundColor Green
} else {
    Write-Host "[1/2] 未检测到已安装的 pak01_dir.vpk" -ForegroundColor Yellow
}

if (Test-Path $GameInfoBak) {
    Copy-Item -Path $GameInfoBak -Destination $GameInfo -Force
    Write-Host "[2/2] 已还原原始 gameinfo.gi" -ForegroundColor Green
} else {
    Write-Host "[2/2] 未找到备份文件 gameinfo.gi.orig_backup，如需还原可在 Steam 验证游戏完整性。" -ForegroundColor Yellow
}
