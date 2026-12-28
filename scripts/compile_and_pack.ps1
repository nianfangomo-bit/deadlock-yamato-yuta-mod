$ErrorActionPreference = 'Continue'

$CsdkRoot = 'F:\csdk13_link'
if (-not (Test-Path $CsdkRoot)) { cmd /c mklink /J 'F:\csdk13_link' 'F:\ai死锁\tools\CSDK13\Reduced_CSDK_13' }
$RC = Join-Path $CsdkRoot 'game\bin\win64\resourcecompiler.exe'
$AddonName = 'yamato_yuta_okkotsu'
$ContentAddon = Join-Path $CsdkRoot "content\citadel_addons\$AddonName"
$GameAddon = Join-Path $CsdkRoot "game\citadel_addons\$AddonName"
$Src = 'F:\ai死锁\addon_src'
$StageDir = 'F:\ai死锁\dist\stage'
$OutVpk = 'F:\ai死锁\dist\pak01_dir.vpk'

# 1. Clean & copy addon_src into CSDK content/citadel_addons
if (Test-Path $ContentAddon) { Remove-Item $ContentAddon -Recurse -Force }
if (Test-Path $GameAddon) { Remove-Item $GameAddon -Recurse -Force }
New-Item -ItemType Directory -Force $ContentAddon | Out-Null
New-Item -ItemType Directory -Force $GameAddon | Out-Null
Copy-Item -Path "$Src\*" -Destination $ContentAddon -Recurse -Force
Copy-Item -Path (Join-Path $CsdkRoot 'content\citadel_addons\billy_audio_template\sounds\encoding.txt') -Destination (Join-Path $ContentAddon 'sounds\encoding.txt') -Force

# 2. Rename panorama *_psd.png -> *.png so image_compiler.vdata compiles them cleanly
$hudFiles = @(
    'panorama\images\heroes\yamato_card',
    'panorama\images\heroes\yamato_sm',
    'panorama\images\heroes\yamato_mm',
    'panorama\images\heroes\yamato_vertical',
    'panorama\images\hud\abilities\yamato\yamato_power_slash',
    'panorama\images\hud\abilities\yamato\yamato_flying_strike',
    'panorama\images\hud\abilities\yamato\yamato_crimson_slash',
    'panorama\images\hud\abilities\yamato\yamato_blinding_steel'
)
foreach ($hf in $hudFiles) {
    $pOld = Join-Path $ContentAddon ($hf + '_psd.png')
    $pNew = Join-Path $ContentAddon ($hf + '.png')
    if (Test-Path $pOld) { Move-Item -Path $pOld -Destination $pNew -Force }
}

$vdata = @"
<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->
{
    generic_data_type = "panorama_image_list"
    image_list =
    [
        panorama:"file://{images}/heroes/yamato_card.png",
        panorama:"file://{images}/heroes/yamato_sm.png",
        panorama:"file://{images}/heroes/yamato_mm.png",
        panorama:"file://{images}/heroes/yamato_vertical.png",
        panorama:"file://{images}/hud/abilities/yamato/yamato_power_slash.png",
        panorama:"file://{images}/hud/abilities/yamato/yamato_flying_strike.png",
        panorama:"file://{images}/hud/abilities/yamato/yamato_crimson_slash.png",
        panorama:"file://{images}/hud/abilities/yamato/yamato_blinding_steel.png",
    ]
}
"@
[System.IO.File]::WriteAllText((Join-Path $ContentAddon 'panorama\image_compiler.vdata'), $vdata, (New-Object System.Text.UTF8Encoding($false)))

# 3. Compile categories with resourcecompiler.exe
Push-Location (Join-Path $CsdkRoot 'game')

Write-Host '=== Compiling Sounds (.wav -> .vsnd_c) ==='
& $RC -game citadel -f -r -i "$ContentAddon\sounds\*.wav" | Select-Object -Last 12

Write-Host '=== Compiling Soundevents (.vsndevts -> .vsndevts_c) ==='
& $RC -game citadel -f -i "$ContentAddon\soundevents\hero\yamato.vsndevts" | Select-Object -Last 8

Write-Host '=== Compiling Character & Weapon Materials (.vmat -> .vmat_c + .vtex_c) ==='
& $RC -game citadel -f -r -i "$ContentAddon\models\*.vmat" | Select-Object -Last 15

Write-Host '=== Compiling Particle Materials (.vmat -> .vmat_c + .vtex_c) ==='
& $RC -game citadel -f -r -i "$ContentAddon\materials\*.vmat" | Select-Object -Last 15

Write-Host '=== Compiling Panorama HUD Icons (image_compiler.vdata -> .vtex_c) ==='
& $RC -game citadel -f -i "$ContentAddon\panorama\image_compiler.vdata" | Select-Object -Last 15

Write-Host '=== Compiling Ability Particles (.vpcf -> .vpcf_c) ==='
& $RC -game citadel -f -r -i "$ContentAddon\particles\*.vpcf" | Select-Object -Last 15

Pop-Location

# 4. Stage compiled outputs and fix HUD _png.vtex_c -> _psd.vtex_c naming
if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
New-Item -ItemType Directory -Force $StageDir | Out-Null
Copy-Item -Path "$GameAddon\*" -Destination $StageDir -Recurse -Force

# Remove helper image_compiler.vdata_c
Get-ChildItem $StageDir -Recurse -Filter 'image_compiler*' | Remove-Item -Force -ErrorAction SilentlyContinue

# Rename *_png.vtex_c -> *_psd.vtex_c inside panorama/images so they override pak01_dir.vpk!
Get-ChildItem (Join-Path $StageDir 'panorama\images') -Recurse -Filter '*_png.vtex_c' -ErrorAction SilentlyContinue | ForEach-Object {
    $newName = $_.Name -replace '_png\.vtex_c$', '_psd.vtex_c'
    Rename-Item -Path $_.FullName -NewName $newName -Force
}

Write-Host '=== Compiled Output Summary ==='
$compiled = Get-ChildItem $StageDir -Recurse -File
Write-Host "Total compiled files: $($compiled.Count)"
$compiled | Group-Object Extension | Select-Object Name, Count | Format-Table -AutoSize

# 5. Pack into VPK
python 'F:\ai死锁\scripts\pack_vpk.py' $StageDir $OutVpk
