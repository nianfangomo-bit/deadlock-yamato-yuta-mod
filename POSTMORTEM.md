# 复盘记录：Deadlock「大和 → 乙骨忧太」Mod 开发与踩坑总结

> 日期：2026-12-28  
> 项目定位：Deadlock（Source 2）客户端外观 / 3D 换模 / 技能 VFX / 语音 SFX 全流程实验

---

## 一、已跑通的技术成果（可复用资产与管线）
1. **Source 2 全自动编译打包链**：
   - 使用 `Source2Viewer-CLI` 解析并提取最新 `pak01_dir.vpk` 资产；
   - 使用 **Reduced CSDK 13**（通过 NTFS 目录联接 `F:\csdk13_link` 绕过 Windows 中文路径 `F:\ai死锁` 导致的 `resourcecompiler.exe` 0-compiled 问题）；
   - 纯 Python 实现 VPK v2 打包（[pack_vpk.py](scripts/pack_vpk.py)）与 `gameinfo.gi` 自动备份/安装/还原脚本（[install_mod.ps1](install_mod.ps1) / [uninstall_mod.ps1](uninstall_mod.ps1)）。
2. **技能粒子与 HUD 替换（实机 100% 生效无报错）**：
   - 批量重构 168 个大和 `.vpcf` 粒子：1 技能「捌」黑红斩击、2 技能苍蓝咒力锁链、3 技能「黑闪」、4 技能深紫里香附体气场；
   - 重绘 4 个技能 HUD 图标与英雄头像卡（`image_compiler.vdata` + `_png.vtex_c` 重命名为 `_psd.vtex_c`）。
3. **语音与音效全替换（实机 100% 生效）**：
   - 使用 Gemini TTS + FFmpeg 合成乙骨日语技能语音与双层怨灵低吼处理的里香语音；
   - 通过重写 `soundevents/vo/generated_vo_hero_yamato.vsndevts` 静音全部 1,763 条大和原版日语女声，并把 42 个关键语音事件替换为乙骨动漫原声。

---

## 二、核心失败原因与避坑清单（为什么最终放弃自研换模）

### 1. 跨角色骨架换模导致 `root_motion` 轴向/姿态偏差（冲刺倒退、姿态发怪）
- **现象**：将基于 Apollo（`fencer`）制作的乙骨 3D 模型迁移到 Yamato（`yamato_v2`）的 509 根骨骼后，尽管做了零轴向扭转对齐（Swing-Only）+ `DATA_TRANSFER` 原生权重迁移，进游戏冲刺时仍出现**往反方向倒退**与重心偏怪的问题。
- **根因**：Blender 导出 FBX 时与 Source 2 `NmSkeleton`（`yamato.vnmskel`）的 `root_motion` 前向轴/绑定参考帧存在差异，且不同英雄的骨骼比例（腿长/骨盆高度差 25cm）会导致 AnimGraph2 根运动与 IK 解算失真。

### 2. Valve 新版 Deadlock 运行时 `Camera Attachment Data` 格式变动（视角卡死 vs 闪退两难）
- **现象**：
  - **不写 `AttachmentList`**：游戏 100% 不闪退，但切换英雄再切回大和时，第三人称相机找不到 `standing_pivot` / `near_00..02` / `far_00..02` / `gunaim_00..02` 导轨锚点，视角会**卡死在原地不动**；
  - **手写 KV3 `AttachmentList`**：即便精确 1:1 复刻原版大和的 22 个挂点三维坐标并反算补偿 `ModelModifier_ScaleAndMirror(0.393701)` 缩放，引擎 `-condebug` 日志仍提示 `Export to RunTime Model` 运行时相机数据格式不匹配，导致进场或左键开火时**直接闪退**。
- **根因**：Valve 近期更新调整了 Deadlock 英雄 `.vmdl_c` 内的相机挂点二进制运行时结构；仅靠 CSDK 13 命令行手写 KV3 难以 100% 还原原版二进制块，必须使用社区专用工具（如 **DeadlockVmdlCompiler** 的 `Sync from game` 功能或 **Grimoire Mod Manager** 的相机二进制修补器）基于原版反编译 `.vmdl` 增量修改。

### 3. Tripo 3D API 计费与免费额度差异
- **踩坑**：Tripo 网页端 Studio（`studio.tripo3d.ai`）提供免费月度积分，但 MCP 插件对接的 Tripo 国际版开发者 API（`developers.tripo3d.ai`）单独计费，新号 API 余额为 `0`，无法直接 0 成本走完“自动四视图 → 拆头拆身 3D 生成”流水线。

---

## 三、后续若重启此类项目的正确姿势
1. **换模必须走社区专用编译器**：使用 **DeadlockVmdlCompiler**（保留原版英雄全部 `ANIM/ASEQ/AGRP/PHYS` 与新版相机运行时数据）+ 在 Blender 中严格保持原英雄 `root_motion` 朝向与比例。
2. **0 元 AI 建模替代**：直接在 Tripo 网页端 Studio 免费生成下载 `.glb`，或使用本机 RTX 3080 本地部署开源 **Hunyuan3D-2 / TRELLIS**。
3. **快速体验推荐**：直接通过 **Deadlock Mod Manager / Grimoire** 安装 GameBanana 上已适配最新版相机的现成大和精品皮肤。
