# Deadlock Mod：大和（Yamato）→ 乙骨忧太（Yuta Okkotsu）& 祈本里香

> 纯客户端合法外观 / 技能特效 / 语音音效 `.vpk` 插件，不修改任何游戏数值或判定。

## 技能与视听改造一览
| 原技能（大和 Yamato） | 乙骨忧太主题改造 |
|---|---|
| **3D 角色建模 & 太刀** | **真 3D 乙骨忧太完整换模（`yamato.vmdl_c`）**：黑色碎发 + 乙骨头部建模 + 高专白色高领制服 + 黑色长裤 + 武士刀，完整绑定至大和 509 根骨骼与 `AnimGraph2` 动画系统 |
| **1 技能 · 拔刀斩（Power Slash）** | **复制宿傩「捌」**：黑红交错漫画斩击网格投影 + 猩红锋利粒子 + 乙骨「捌！」语音与多段斩裂音效 |
| **2 技能 · 飞燕突袭（Flying Strike）** | **咒力锁链瞬步**：苍蓝/幽紫咒力粒子拖尾 + 咒力锁链疾驰音效 |
| **3 技能 · 绯红斩 & 重击（Crimson Slash / Heavy Melee）** | **「黑闪（Black Flash）」**：黑红锯齿空间闪电地面裂痕 + 乙骨「黒閃！」语音 & 重击黑闪雷暴音效 |
| **4 技能大招 · 暗影变身（Shadow Transformation）** | **「完全显现 · 祈本里香附体」**：深紫/苍白怨灵气场 + 里香虚影印记 + 乙骨「来い、里香！」与里香双层怨灵低吼语音 |
| **HUD 立绘与技能图标** | 替换大和英雄头像卡、小地图图标及 1/2/3/4 全套技能图标 |

## 一键安装 / 卸载
- **一键安装**（自动备份 `gameinfo.gi`、启用 `citadel/addons` 并部署 `pak01_dir.vpk`）：
  ```powershell
  powershell -ExecutionPolicy Bypass -File "F:\ai死锁\install_mod.ps1"
  ```
- **一键还原卸载**：
  ```powershell
  powershell -ExecutionPolicy Bypass -File "F:\ai死锁\uninstall_mod.ps1"
  ```

## 重新编译（修改素材后）
```powershell
python "F:\ai死锁\scripts\build_audio.py"
python "F:\ai死锁\scripts\build_visuals.py"
powershell -ExecutionPolicy Bypass -File "F:\ai死锁\scripts\compile_and_pack.ps1"
```
