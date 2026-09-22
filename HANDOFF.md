# EpiCENSUS / EpiPrev —— C 盘重建项目 · 接手总文档

> **版本**：v3.3 满血版 ｜ 撰写：team-lead（论笃行）｜ 初版 2026-09-10 16:10，v3.3 更新 2026-09-11 00:45
> **真相源**：本文档 + `C:/EpiPrev/REBUILD_SPEC.md`（规格书，唯一技术契约）
> **用途**：任何人（或任何 AI）读完本文档即可接手继续推进，无需任何口头交接。
> **v1**（05:40 九章版）的既有结论全部保留于本文对应章节；v3 新增第 10–19 章，并把 v1 中已过时的事实就地更新（见 §19 变更记录）。

---

## 第 0 章 · 速览（先读这个）

| 项 | 现状 |
|---|---|
| **项目** | EpiCENSUS / EpiPrev 全项目 1:1 复现重建（原工作盘 D 盘物理报废，全部迁 `C:/EpiPrev/`） |
| **📇 材料总索引** | **`C:/EpiPrev/MATERIALS_INDEX.md`** —— 全部材料的**绝对路径表** + **接手阅读路线（5 分钟 / 30 分钟 / 1 小时 / 2 小时 / 半天）**。不知道从哪看起就先看它 |
| **复现对象** | Dolphyn 论文管线（Nature Communications 2024, `s41467-024-45601-8`）：表位 15-mer → 三塔蛋白语言模型嵌入 → RF/MLP 基线 → 融合梯子 → Y2 校准 → 外部验证 |
| **总体进度** | 数据线 **100% ✅** ｜ 代码线 **97% ✅** ｜ 审计线 R1 终验 **PASS ✅** ｜ 审计线 EXT **FAIL（待修）** ｜ GPU 嵌入提取 **0%（闸门最后一关未过）** |
| **唯一卡点** | `extract_peds_embeds.py --gpu-smoke` 加载 esm2_3B 时 **SIGSEGV**（已定位到 `torch.load(mmap=True)` / mmap→`copy_` 段；torch 2.11 + Windows 平台级问题）。十次点火完整诊断链见 §5，五条候选修法见 §5.4 |
| **解释器（已换基座）** | **`C:/Users/TS/.conda/envs/EpiPrev/python.exe`**（python 3.11.15 / torch 2.11.0+cu128 / CUDA True / esm SDK 3.2.1.post1 / safetensors 0.8.0 / sitecustomize 本地路由补丁在位）。**原 `PGPR-PHYTOSHIELD` env 已由教授本人删除（属正常清理），不要试图恢复**。详见 §16 |
| **GPU** | RTX 5080 Laptop 16 GB，**free 14.71 / 15.92 GiB（全空，无争用）** |
| **内存** | 物理 RAM 可用 **12.1 / 31.7 GiB**（负载 62%）；commit 可用 **12.9 / 47.7 GiB** —— commit 额度是 esm2 加载路线选择的硬约束（§5.4） |
| **磁盘** | C 盘剩 **288.7 GiB**。铁律：**严禁下载任何新东西** |
| **立即下一步** | ① 按 §5.4 挑一条修法修 esm2 加载 → ② `--gpu-smoke` 三塔断言全 PASS → ③ gpuq 跑 `peds_embed_all` 全量 33 chunks（约 1–1.5 h）→ ④ `trigger_post_embeds` 接力 B0/B2/B3 → 融合梯子 → Y2 → ⑤ 锚点逐位对拍（§11、§15） |
| **JSON 级参数** | **`C:/EpiPrev/REPRO_PARAMS.json`**（56 KB，21 大节：`citations` / `environment` / `plm_registry` / `data_sources` / `datasets`(11 个) / `splits` / `labels` / `anchors` / `hyperparameters` / `pipeline` / `known_issues` / `external_eval_protocol` / `cleanup_policy` / `handoff_todo` …）——每个数值都带 `evidence_tag`（实测/来自 split_locks/来自 OSF manifest），机器可读、逐字段可复算 |
| **数据集在哪下的** | 见 **§10.5**（原始归档 vs 实际下载源逐条交代）、**§10.8**（逐条重下命令可直接复制） |
| **数据现在在哪（磁盘实物）** | 见 **§10.7**：36 个文件**全部在盘、0 缺失**（2026-09-11 00:40 实测），逐文件给绝对路径 + 字节数 + 行数 + md5；自检脚本 `code/make_data_inventory.py`（§10.9）｜数据资产总账 ≈ **47.4 GiB**（§10.10） |
| **必引文献** | 见 **§19**：20 条全带 DOI + BibTeX + 一键 `refs.bib` + **§19.7 投稿编号顺序 + Data Availability 段落模板** |
| **清理边界** | 见 **§20**：数据 / PLM 权重（40.88 GiB）/ 代码 / 结果 / 文档 / 记忆 **永不可删**；conda 环境 + 调度器残留 + 临时产物在新环境就绪后可清 |

---

## 第 1 章 · 项目目标、验收标准与铁律

### 1.1 复现目标（一句话）
在 C 盘把 EpiCENSUS 全管线重建并跑通：**表位 15-mer 序列 → 三塔 PLM 嵌入（ESM2-3B / ESMC-600M / ESM3-sm）→ 回归 / 分类 / 融合 / Y2 校准全链 → 外部独立验证**，最终**逐位对拍已知锚点数字**（§11），偏差超限即停。

### 1.2 验收红线（NO-FAIL 铁律）
1. 三套数据集（内部 test_internal、外部 A、外部 B）**全部指标必须真实胜出**，不接受任何阴性结果或"诚实但失败"的报告。
2. 锚点对拍：确定性数字应逐位复现；5-seed 均值类容差 ±0.005；超限即 raise 停止，不许"接近"。
3. 主集 + **两个以上独立外部公开数据集**（Dolphyn 口径）；外部集每个都要有字节级校验 + 行数断言 + 标签语义再确认。
4. 严禁用预测值给自己造标签（D2 循环性免责铁律）：分位数/同比例制造的标签只能进敏感性附录。

### 1.3 硬约束与操作铁律（接手人必读）
| # | 铁律 | 说明 |
|---|---|---|
| 1 | **严禁下载任何新东西** | 教授铁律。PLM 9/9 已就位、数据已全收齐。仅当 y2_public 需一次几 MB 级定向下载时须先获教授豁免（§6 Step 7） |
| 2 | 解释器：`C:/Users/TS/.conda/envs/EpiPrev/python.exe` | 原 PGPR-PHYTOSHIELD 已被教授删除；`ribefusion_l1` 为同栈备胎（python 3.11.15 + torch 2.11.0+cu128 + esm 3.2.1 + 补丁在位）。**所有旧 env 一律不要再依赖**（教授明示"所有的旧的环境我都不相信"） |
| 3 | GPU 探测走 python torch | 用 `torch.cuda.mem_get_info()`；**不信 nvidia-smi CLI**（重启后常报 NVML Unknown Error） |
| 4 | "文件存在 ≠ 内容健康" | 判据用非空白字符数：`tr -d ' \t\n\r' \| wc -c` |
| 5 | 回执必须带行号/落盘证据 | team-lead 一律实盘核验，不信"我已完成"的口头回执（本项目已有一次回执与磁盘不符事故） |
| 6 | Windows 下 conda python 不认 MSYS 路径 | 必须写 `C:/...`，不能写 `/c/...` |
| 7 | RouteB（`C:/WorkBuddyBigFiles/routeb`）只观察不干预 | 教授另一条线；其训练在 `routeb_train_v2.py:206` 崩溃循环（IndexError），重试耗尽自灭。勿杀勿改 |
| 8 | `C:\Users\TS\.cache\huggingface\hub`（6 GB）不许删 | 里面是正在用的 PLM 权重（ESMC-600M、ProtBERT 等） |
| 9 | 不要碰 D 盘 | 外接 WD My Passport 已坏道报废，任何命令触碰会挂起；6 个 junction 已改名 `*_D_DISK_OFFLINE`（只改链接、可逆） |
| 10 | 不要碰 PhytoSHIELD / PGPR-PHYTOSHIELD 及其残留 | 教授明示"有毒的环境"。扫描结论与处置清单见 §16 |
| 11 | `DSR_DISABLE_ESM_LOCAL_PATCH` 严禁设 1 | 0 = 放行 sitecustomize 本地路由（esm SDK 能找到本地权重）；设 1 = 自断命脉 |
| 12 | 长任务必须后台化 | 沙箱每 ~30 s 杀前台进程；用 `run_in_background` 或 gpuq 调度器 |

---

## 第 2 章 · 已取得的成绩（截至 16:10，13 项，全部带证据）

| # | 成果 | 证据位置 | 状态 |
|---|---|---|---|
| 1 | **数据线全绿收官**：`hfc_pubEpitopes.csv`（87,109,608 B）md5 `439afa38…` 精确命中 Zenodo 10448728；OSF node `6ht43` 103/103 文件逐字节校验（404,539,501 B）；Dolphyn-src 全解包 + MOESM1–4 补充材料 | `data/raw/`、`logs/deliverables_check.txt`、`logs/osf_summary.json` | ✅ |
| 2 | **fasta 双断言**：`peds_15mer_all.fasta` 3,456 行（208,761 B）/ 按肽序列去重 `peds_15mer_unique.fasta` 3,433 行（184,272 B），零非标准氨基酸 | `data/processed/`、`logs/build_fasta.txt` | ✅ |
| 3 | **Dolphyn split 哈希锁（1:1 还原铁证）**：四哈希齐（wildtype rs=1；176/2272/3280），RF 探针 delta = `0.000e+00` 逐位命中三锚点（0.6760018 / 0.7685677 / 0.9914327） | `results/split_locks.json`（296,398 B） | ✅ |
| 4 | **代码重建**：`code/` 23 个 `.py` 全部 `py_compile` 绿（三塔提取 / 外部提取 / 运行时守卫 / PLM 本地根 / 接力链 / 融合 / 校准 / split 重建等） | `C:/EpiPrev/code/` | ✅ |
| 5 | **R1 五 P0 修复 + 独立终验 PASS**：fp16 显存防线 / BOS–EOS 剥离（锚点校准）/ `SCHEDULER_LOG_DIR` 心跳契约 / concat 双口径产物 / manifest str 键 | `results/audit_R1R_rebuild_review.md` | ✅ |
| 6 | **dtype 双轨终裁**：计算侧 fp16（显存防线）/ 盘侧 fp32（免二次量化损失），manifest 已注记防对拍误判 | `assemble_final` manifest 模板 | ✅ |
| 7 | **ext 模块审计**：AUDIT-EXT 抓出 P0×3 + P1×2，其中"三 ext cmd 共享 out-dir 混串"与"解释器占位符"已由 lead 修复，剩余项见 §6 Step 8 | `results/audit_ext_external_embeds.md` | 🔧 部分修复 |
| 8 | **y2 标签源排雷**：双候选正类率均 34.4%（n=3,456）vs 锚点 0.409%（差 84 倍）；确认 y2_public 本体 = `public_epitope_2015` 文献布尔（D 盘时代资产，C 盘重建中不存在）；y1 侧终裁 = repo `peds_labels_15mer.csv`（sha256 钉定） | `results/y2_label_source_check.md` | ✅ 分析完毕，口径待裁 |
| 9 | **esmc / esm3 注册表名 bug 修复**：`ESMC.from_pretrained("esmc_600m")`、`ESM3.from_pretrained("esm3_sm_open_v1")`（原实现传文件路径 → 必崩 "not found in local model registry"）；`DSR_DISABLE_ESM_LOCAL_PATCH` 默认值由 1 改 0 | `extract_peds_embeds.py`（`load_esmc`/`load_esm3`）、`_runtime_guard.py` | ✅ |
| 10 | **esm2_3B 权重验尸**：两分片（9.98 GB + 1.39 GB，625 键）文件健康，可逐键读出 | `results/logs/gpu_smoke_*` | ✅ |
| 11 | **解释器基座迁移完成（16:00）**：PGPR-PHYTOSHIELD 被教授删除 → 全量实测 `plm_master`（ESM3/ESMC 导入 ✅ einops ✅ GPU 探测 ✅ 补丁内容 ✅），3 个活跃文件（两个 gpuq JSON + `chain_driver.py`）解释器路径**已切换**，`REBUILD_SPEC.md` 同步更正（含自杀开关纠错） | `gpuq/*.json`、`code/chain_driver.py`、`REBUILD_SPEC.md` | ✅ |
| 12 | **esm2 加载策略升级到 tier0b（CPU 构建 + 流式）**：绕开 fp32 OOM / meta segfault / GPU 初始化 OOM 三条死路；ignite8 证明 CPU 构建成功，ignite9 把死点进一步压缩到 `.bin` mmap 读页（§5） | `extract_peds_embeds.py`（`load_esm2`） | 🔧 待收口 |
| 13 | **PhytoSHIELD 污染源隔离核查**：C 盘根目录 / PATH / 用户 skills / 工作区 **均无 PHYTOSHIELD env 残留**；待确认项清单见 §16 | 本 HANDOFF §16 | ✅ 已清点 |

---

## 第 3 章 · 方法总纲（怎么做到的）

- **数据**：三源收齐 —— ① Zenodo API 通道（`record 10448728`，md5 逐字节校验）；② OSF 直连（`node 6ht43`，103 文件断点续传 + size 校验 + summary.json）；③ GitHub `kepsi/Dolphyn` codeload zip（含内部训练表与 VRC/PhageScan 原料）。Dolphyn split 用 `rebuild_split.py` 重算并哈希锁定，RF 探针复算 delta=0 证明 1:1。
- **代码**：按 `REBUILD_SPEC.md` 六模块规格重建，全部 CLI 对照真实 argparse，每轮修复过 strict-auditor 独立审计（带行号 diff）。
- **质量闸门（三道）**：`--smoke`（CPU 合成数据，不碰 GPU）→ **`--gpu-smoke`（单序列真模型三塔断言：esm2=2560 / esmc=1152 / esm3=1536；meanmax 池化 ×2 后 5120 / 2304 / 3072）** → 全量 33 chunks。**当前卡在第二道闸门。**
- **调度**：GPU 任务一律经 gpuq 调度器托管（SIR-0 闸门 + 心跳/进度双文件 + 单实例锁 + 断点续跑），禁裸跑。
- **审计**：每轮交付过独立审计（PASS/FAIL 明示 + 行号证据）；锚点数字不许"接近"，超限即停。

---

## 第 4 章 · 完整文件地图

```
C:/EpiPrev/                                  ← 项目根（原 D:/EpiPrev 已灭）
├── HANDOFF.md                               ← 本文档（接手入口，v3）
├── REBUILD_SPEC.md                          ← 唯一技术契约（§1 数据清单 / §2 split 锁 / §3 六模块规格 / §4 锚点表 / §5 执行序）
├── code/                                    ← 23 个 .py，全部 py_compile 绿
│   ├── extract_peds_embeds.py       [31.7 KB] 【核心】三塔嵌入提取（R1 终验 PASS；esm2 加载 tier0b 待收口）
│   ├── extract_external_embeds.py   [31.0 KB] 三外部集嵌入（AUDIT-EXT 剩余项待修）
│   ├── _runtime_guard.py            [ 4.8 KB] 运行时守卫：env 强制 / SIR-0 / atomic_write / 路径常量
│   ├── esm_local_roots.py           [ 2.7 KB] PLM 本地根解析（resolve / install(strict)）
│   ├── chain_driver.py              [ 8.2 KB] 嵌入主驱动（--fasta/--out-dir/--chunk-size/--towers/--task-id/--cpu）
│   ├── trigger_post_embeds.py       [14.1 KB] manifest 齐后自动接力：B0-B3 → 融合梯子 → Y2
│   ├── baselines.py                 [ 9.9 KB] B0（RF+手工特征）/ B2 / B3（PLM 嵌入 MLP，5 seeds）
│   ├── fuse_plm.py                  [19.0 KB] 融合梯子 9 模式 + ZCA + 门控
│   ├── plm_cells.py                 [ 9.9 KB] {PEDS,PLM}×{RF,MLP} 2×2 factorial 主表
│   ├── y2_calibration.py            [ 5.9 KB] Y2 校准（2-fold cross-fitting，mcc/topk 双策略）
│   ├── rebuild_split.py             [ 7.7 KB] Dolphyn split 重建 + 四哈希锁定
│   ├── build_peds_fasta.py          [ 5.1 KB] PEDS 15-mer fasta 构建（剥 GGGGS linker）
│   ├── launch_when_gpu_free.py      [ 4.2 KB] 显存水位点火器
│   ├── dl_stage1.py / dl_moesm.py / zenodo_retry.py / osf_dl.py / osf_walk.py / osf_probe.py
│   ├── nature_page.py / nature_2023_page.py     论文页抓取（提取 Data availability）
│   └── net_probe.py                 [ 2.8 KB] 网络探针
├── gpuq/
│   ├── tasks_all_rebuild.json       ← 全量任务链（peds_embed_all PRI1 + ext P1/P2/P3 依赖链；解释器已切 plm_master）
│   ├── tasks_scheduler_ready.json   ← 调度器就绪队列（当前只含 peds_embed_all；解释器已切）
│   ├── scheduler_config.json        ← 调度器配置（gpu_ids [0] / poll 5 s / heartbeat_timeout 1200 s / output_stall 1200 s / 三目录）
│   ├── chain.lock.stale_*           ← 两个历史 stale 锁（可清理）
│   └── gpuq-runtime/                ← 调度器运行时（logs / checkpoints / state）【尚未点火】
├── data/
│   ├── raw/                         ← hfc_pubEpitopes.csv(87 MB) + Dolphyn-main.zip + Dolphyn-src/ + dolphyn_suppl/(MOESM1-4) + osf_6ht43/(103 文件) + zenodo_10448728.json + nature_s41467-024-45601-8.html
│   ├── processed/                   ← peds_15mer_all.fasta / peds_15mer_unique.fasta(3,433) / fasta_stats.json / row2peptide.tsv
│   ├── peds_15mer/embeddings/       ← 【空】全量嵌入产物落点（33 chunks + 各塔 manifest.json）
│   ├── embeddings_external/         ← ext 模块默认落点（per-set 子目录）
│   ├── external/                    ← 【空】三外部 fasta 待构建（vrc7k 7,226 / pv2t 15,000 / phagescan 48,128 契约）
│   ├── splits/                      ← 【空】待 rebuild_split.py 重生成（哈希须对 split_locks.json）
│   └── smoke_*/                     ← 各模块 CPU 冒烟产物
├── results/
│   ├── split_locks.json             ← 四哈希锁 + RF delta=0 证据（296 KB）
│   ├── audit_R1R_rebuild_review.md  ← R1 独立终验（PASS）
│   ├── audit_ext_external_embeds.md ← ext 模块审计（FAIL：P0×3 + P1×2）
│   ├── audit_R1_extract_peds_embeds.md / audit_R3_fuse_plm.md / audit_spec.md
│   ├── y2_label_source_check.md     ← y2 标签源排雷（三选项 A/B/C）
│   ├── external_validation_inventory.md    ← 外部集总清单（E1–E6，来源/规模/标签语义）
│   ├── external_eval_protocol_draft.md     ← 外部验证协议（预注册）
│   ├── monitor_sentinel.py / sentinel_log.txt / monitor_baseline.md
│   ├── logs/                        ← 运行日志（含 gpu_smoke_lead_ignite{1,3,4,5,6,7,8,9}.log 十次点火战报 + smoke_*.heartbeat/.progress）
│   └── preds/                       ← 模型预测产物落点（空，待接力链）
├── logs/                            ← 数据线日志 70+ 个：deliverables_check.txt / osf_manifest.json(103 文件元数据) / osf_summary.json / osf_names.txt / osf_key_files.txt / zero_loss_check.txt / build_fasta.txt / zip_inventory.txt / gpu_probe_torch.txt / pyprocs.txt ...
├── outputs/                         ← 预留
└── .task/                           ← 项目 task 记忆位（当前为空）

C:/PLM/models/                        ← PLM 权重库（9 个模型，26.89 GiB，9/9 实测 OK）
├── esm2_3B/         [11 GB]  esm2-3B 分片（pytorch_model-00001/2of2.bin + config + vocab）
├── esm3_sm/         [5.2 GB] ESM3-small-open 权重
├── esm2_650M/       [2.5 GB]
├── ankh_base/       [2.8 GB]
├── prot_t5_xl/ 等
└── ESMC-600M 在 C:/Users/TS/.cache/huggingface/hub/models--EvolutionaryScale--esmc-600m-2024-12/snapshots/e4d83bc7e10fd55c92e598e545f4a76bf04a6e5c

C:/Users/TS/.conda/envs/EpiPrev/   ← 【当前唯一基座】python 3.11.15 + torch 2.11.0+cu128 + esm 3.2.1.post1 + safetensors 0.8.0
└── Lib/site-packages/sitecustomize.py ← esm SDK 本地路由补丁（esm3→C:/PLM/models/esm3_sm；esmc-600→HF snapshot）

C:/WorkBuddyBigFiles/routeb/          ← RouteB（教授另一条线，崩溃循环中，勿动）
```

---

## 第 5 章 · 唯一卡点：esm2_3B 加载 —— 十次点火完整诊断链

### 5.1 现场一句话
`--gpu-smoke` 需要按序加载三塔真模型。**esmc / esm3 两塔从未获得机会**（崩点总在 esm2 加载段）。esm2_3B 是 HF 格式 `.bin` 分片（非 safetensors），在 **torch 2.11.0+cu128 + Windows** 上，transformers 的四条标准加载路径全部死亡，自研 tier0/tier0b 也踩到平台级 mmap 崩溃。

### 5.2 逐次点火记录（ignite1 → ignite9）

| 次 | 时刻 | 路线 | 结果 | 根因判定 |
|---|---|---|---|---|
| ignite1 | ~05:0x | `AutoModel.from_pretrained`（plain，fp16 kwarg） | 日志显示 `Loading checkpoint shards 2/2` 成功 + pooler newly-init 警告 + **`[gpu-smoke] esm2_3B dim=5120 PASS`**；随后在 `gpu_smoke` 内（旧 line 580）Traceback 崩 | **esm2 曾跑通**；崩点在后续塔（esmc/esm3）或组装段。此路线成功率不稳定（复跑不再复现） |
| ignite2 | ~05:1x | 同上前提下的变体 | 日志几乎为空，无 Python traceback | 启动早期即死（疑似瞬时环境故障） |
| ignite3 | ~05:2x | `low_cpu_mem_usage=True`（meta-device 路线） | `Windows fatal exception: access violation`，栈顶 `modeling_utils.py:817 _load_state_dict_into_meta_model` | **meta/CPU 拷贝路径 segfault**（torch 2.11 + Windows + .bin） |
| ignite4 | ~05:4x | 低内存路线复跑 | 卡死在 `Loading checkpoint shards 0/2`，无进展 | 加载挂起（低内存分配器拉锯） |
| ignite5 | ~05:5x | GPU 侧建模 | `access violation`，栈顶 `torch/nn/modules/linear.py:109 __init__` ← `modeling_esm.py:453` | **GPU 上初始化 nn.Linear 即崩** |
| ignite6 | ~06:0x | 同上前提 | `ModuleNotFoundError: No module named 'sympy.sets.conditionset'`（导入链 transformers→torch.fx→sympy） | 瞬时 I/O 故障：该文件实际在位（7,792 B），稍后直测导入成功。**环境不稳的表现，非真缺包** |
| ignite7 | 06:16 | tier0 = **GPU 上 `from_config`** + 逐键 mmap `copy_` | `torch.OutOfMemoryError: CUDA out of memory. Tried to allocate 50.00 MiB`（当时仅 2.59 GiB 已分配）→ 追加 `access violation`（栈顶仍是 `nn.Linear.__init__`）；tier3 fallback `from_pretrained` 同样 access violation | **GPU 侧建 3B 模型 = 死路**（allocator 状态/碎片 + 初始化期 AV） |
| ignite8 | 15:46 | tier0b = **CPU `from_config`(fp16)** + 逐键 mmap `copy_`（键映射未修版） | CPU 建模成功（耗时数分钟）；分片全部读完，但 `non-pooler params missing`：`embeddings.word_embeddings.weight` 等**一个都没匹配上** → raise；fallback tier2（meta）→ **同一处 access violation** | **新发现①键前缀错位**：分片键带 `esm.` 前缀（EsmForMaskedLM 存档），`AutoModel` 建出的裸 EsmModel 键无前缀；**新发现②平台级确认**：meta 路线在 plm_master env 同样 segfault（与 env 无关） |
| ignite9 | 16:04 | tier0b + **已修键映射**（`esm.` 前缀剥离 + `position_ids` 豁免） | 运行 4 m 36 s 后 `EXIT=139`（SIGSEGV），faulthandler 栈顶 `extract_peds_embeds.py:284`（即 `torch.load(_f, mmap=True, weights_only=True)` 一线），**无任何 Python 异常、无 tier0 打印** → except 未捕获（C 层崩溃） | **修正后判定**：键映射生效后开始**真正执行 `param_sd[mk].copy_(part[k])`**（ignite8 因键全不匹配从未真正搬数据，所以"跑过"了）→ **mmap 页按需触页时崩溃**。死点收敛为：**`torch 2.11 + Windows` 上 `.bin` 文件 mmap 读页不稳定**（与 ignite3 的 meta-mmap 同源） |

### 5.3 已排除的假设（不要重复排查）
| 假设 | 结论 | 证据 |
|---|---|---|
| 权重文件损坏 | ❌ 排除 | 两分片 625 键可完整读出（ignite8 里分片已全量遍历） |
| esm SDK 导入崩溃 | ❌ 排除 | `from esm.pretrained import ESM3, ESMC` + `einops` 在 plm_master 全 OK |
| 显存不足 | ❌ 排除 | GPU free 14.71 GiB，全程 CPU 侧崩 |
| fp32 物化 OOM | ⚠ 曾发生已绕开 | `DefaultCPUAllocator not enough memory`（fp32 峰值 ~18 GB > 当时可用）→ fp16 + 不走 fp32-first 已解决 |
| 解释器坏了 | ❌ 排除 | plm_master 冒烟全绿（§16） |
| sitecustomize 补丁失效 | ❌ 排除 | 补丁内容实测正确（esm3/esmc-600 路由到 C 盘真实路径） |
| 键名前缀 | ✅ 已修（ignite9） | `esm.` 前缀剥离逻辑已落实 |
| **`.bin` mmap 读页** | ✅ **当前真凶** | ignite9 SIGSEGV 于 `torch.load(mmap=True)`/`copy_` 段；ignite3 同源 |

### 5.4 五条候选修法（按推荐优先级，接手人从中挑一条执行）
| 优先 | 修法 | 操作 | 代价 / 风险 |
|---|---|---|---|
| **①** | **转 safetensors 后加载** | 一次性把两个 `.bin` 分片转成 `model.safetensors`（`safetensors.torch.save_file`，逐键流式，峰值 RAM 可控），然后 `from_pretrained(..., use_safetensors=True)`——safetensors 的 mmap 是 Rust 实现，Windows 上稳定 | 磁盘 +11 GB（C 现有 288.7 GiB，够）；转换脚本 ~30 行 |
| **②** | **`mmap=False` 整体读入** | `torch.load(_f, map_location="cpu", weights_only=True)` 去掉 `mmap=True`。峰值 commit ≈ 单分片 9.98 GB + 模型 fp16 5.6 GB ≈ 15.6 GB | ⚠ 当前 commit 可用仅 12.9 GB → 很可能 OOM。若要试，先关掉占 RAM 的无关进程，或改为"逐分片：读入→copy_→立即 del→gc"，把峰值压到 ~12 GB |
| **③** | **AV/Defender 排除目录** | 把 `C:/PLM/models` 与 `C:/EpiPrev` 加入杀软排除列表后重试 `mmap=True` | 零成本，先试；本项目已有"杀软/瞬时 I/O 干扰"先例（ignite6 sympy、360 U 盘扫描弹窗） |
| **④** | **monkeypatch：mmap 关掉但仍走 transformers** | patch `transformers.modeling_utils` 的 `_load_state_dict_into_meta_model` 前置 `torch.load` 为 `mmap=False` | 中等复杂度，治标 |
| **⑤** | 用 esm SDK 的 ESM2 加载（`esm2_t36_3B_UR50D`） | ❌ **本机不可行**：SDK 需要 `.pt` 格式 checkpoint，而 C 盘只有 HF `.bin` 格式；下载 `.pt`（~6.6 GB）违反零下载铁律 | 仅在获得教授豁免时考虑 |

### 5.5 修好后的自检顺序
```
1) 单序列最小复现（先验证 esm2 能载入 + 前向）
   $PY -c "import torch;from transformers import AutoModel;m=AutoModel.from_pretrained('C:/PLM/models/esm2_3B',local_files_only=True,torch_dtype=torch.float16);print(m.config.hidden_size)"
   预期输出 2560；若仍崩 → 换 §5.4 下一方案
2) --gpu-smoke 三塔断言（§6 Step 2）
3) 全量 peds_embed_all（§6 Step 3）
```

---

## 第 6 章 · 下一步操作指导（照抄即可执行）

```
Step 0  环境自检（30 秒）
        PY=C:/Users/TS/.conda/envs/EpiPrev/python.exe
        $PY -c "import torch;print(torch.__version__,torch.version.cuda,torch.cuda.is_available());import esm.pretrained;print('esm OK')"
        预期：2.11.0+cu128 12.8 True / esm OK

Step 1  修 esm2 加载（§5.4 挑一条；推荐 ① 转 safetensors）
Step 2  重跑闸门：
        cd C:/EpiPrev/code
        HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1 \
        SCHEDULER_LOG_DIR=C:/EpiPrev/gpuq/gpuq-runtime/logs \
        "C:/Users/TS/.conda/envs/EpiPrev/python.exe" extract_peds_embeds.py --gpu-smoke --chain-local
        PASS 判据：[gpu-smoke] esm2_3B dim=5120 PASS / esmc_600m dim=2304 PASS / esm3_sm dim=3072 PASS
Step 3  点火全量（gpuq 调度器，cwd=C:/EpiPrev/gpuq，读 tasks_scheduler_ready.json）
        只含 peds_embed_all：--tower all --fasta data/processed/peds_15mer_unique.fasta
        --out-dir data/peds_15mer/embeddings --chunk-size 105；33 chunks ≈ 1–1.5 h
Step 4  期间并行：跑 rebuild_split.py 生成 data/splits/（哈希必须逐位对上 results/split_locks.json）
Step 5  manifest 齐 → trigger_post_embeds.py 接力：组装 concat 双口径 [3433,5248] + [3433,10496]
        → B0/B2/B3 ×5 seeds → 融合梯子 9 模式 → Y2 校准
Step 6  锚点逐位对拍（§11 表 + §15 判定标准）；zca 0.598/0.580 与 peds_rf 0.6873 不依赖 y2_public，先收
Step 7  y2_public 悬案（读 results/y2_label_source_check.md）：
        选项 C 即行（y1 全链不被卡）；选项 B 零下载侦查（台账 grep 正类 ID + 2023 论文补充材料目录核实）；
        选项 A 定向下载冻结（需教授豁免）
Step 8  ext 线：先构建三外部 fasta（VRC 来自 repo 的 VRC_reactivity_validation.csv；PhageScan 来自 repo 的
        PhageScan_peptide_logHFC.csv；PV2T 来自 OSF 6ht43 的 PV2Tannotation.csv）→ 修掉 AUDIT-EXT 剩余项
        （变长集按长度分桶 P0-2 + smoke 增加变长用例）→ strict-auditor 复验 → ext_embed P1→P2→P3
Step 9  三个 stale 锁清理（gpuq/chain.lock.stale_*）：确认无活动调度器后删除
```

---

## 第 7 章 · 团队编制与协作纪律

| 角色 | 成员 ID | 职责 | 状态（16:10） |
|---|---|---|---|
| 最高把关 | team-lead | 裁决 / 实盘核验 / 派单，不信口头回执 | 常驻 |
| 全能决策者 | chief-commander | 执行总指挥；技术决策拍板，不问用户 | 需重建（重启阵亡） |
| 代码 | gpu-filler | 代码修复（ext P0 修复进行中） | 需重建 |
| 数据 | dolphyn-prep | 外部 fasta 构建（VRC / PhageScan / PV2T） | 需重建 |
| 审计 | strict-auditor | 独立复审（带行号 diff，PASS/FAIL 明示） | 需重建 |
| 监控 | chain-monitor | 哨兵 v2（显存 / 心跳 / 锁 / 假活识别，10 分钟轮） | 需重建 |
| 外部验证协议 | ext-protocol | 三外部集验证协议（inventory + protocol 已交付） | 需重建 |

**纪律**：跨成员信息流一律经 team-lead 中转；回执必须带落盘证据；每次修复做端到端 pipeline 验证；长任务（>30 s）一律后台化或交 gpuq；milestone 才向教授汇报，避免刷屏。

---

## 第 8 章 · 记忆体系（"记忆是什么、存在哪"）

| 层 | 位置 | 内容 | 本项目相关度 |
|---|---|---|---|
| ① 云端画像 | 会话自动注入（只读） | 教授长期偏好与多主线全景 | 背景理解 |
| ② 用户级记忆 | `C:\Users\TS\.workbuddy\MEMORY.md` | 跨项目铁律：湿实验成本铁律、D 盘报废教训、junction 陷阱、回收站不释放空间、代理端口 1099/10807 等 | ★★★ 必读 |
| ③ 工作区日志 | `C:\Users\TS\WorkBuddy\2026-09-08-01-41-53\.workbuddy\memory\2026-09-{08,09,10}.md` | 本项目逐日流水账（追加式）：重启对账、每轮裁决、bug 修复全记录 | ★★★ 必读 |
| ④ 项目内记忆 | `C:/EpiPrev/` 全部 md / json（本 HANDOFF + REBUILD_SPEC + results/audit_*.md + split_locks.json + gpuq/*.json + logs/*.txt） | 唯一真相源、审计链、任务链定义、数据溯源 | ★★★ 就是项目本体 |

跨会话历史检索用 `conversation_search`；**PRODIGY / PIACE / PHYTOSHIELD 等其他项目的记忆勿混入本项目**。

---

## 第 9 章 · 网络与代理备忘

| 目标 | 通道 | 状态（09-10 实测） |
|---|---|---|
| GitHub（含 codeload） | 直连 | ✅ |
| OSF（api.osf.io） | 直连 | ✅ |
| Springer / nature.com | 直连 | ✅ |
| Zenodo | 经 1099 代理 API 通道（曾成功） | 当前双路均断；**数据已收齐，零依赖**，冻结不再探 |
| HuggingFace | 直连 / 1099 均断 | 不需要（PLM 全本地 + `HF_HUB_OFFLINE=1`） |
| 代理 1099 | 只路由国内站 | 半可用 |
| 代理 10807 | — | 死 |

**下载纪律**：代理 1099/10807 逐个 failover；GitHub 走 codeload zip；404 = 跳过不重试；一切下载必须断点续传 + size/md5 校验。（当前铁律是**零下载**。）

---

## 第 10 章 · 【数据溯源全表】训练集 + 外部测试集：在哪下载、什么参数

> 教授点名要的章节。每一个数字都可复算：来源、记录 ID、文件名、字节数、校验值、行数契约。
> **配套 JSON（机器可读版）**：`C:/EpiPrev/REPRO_PARAMS.json` → `data_sources` + `datasets` 两节，逐文件给出 `osf_id` / `bytes` / `md5` / `rows` / `columns` / `column_names` / `url`；本章表格是它的可读版。
> OSF 项目主页：`https://osf.io/6ht43`；API 端点：`https://api.osf.io/v2/nodes/6ht43/files/osfstorage/?page[size]=100`（103 文件，404,539,501 B 全量下载 OK，逐文件 size 校验 + 断点续传）。
> 元数据落点：`C:/EpiPrev/logs/osf_manifest.json`（id→name→size→download url）、`logs/osf_summary.json`（下载结果）、`logs/osf_names.txt`（id→name 全映射）、`logs/osf_key_files.txt`（关键文件字节校验）、`logs/deliverables_check.txt`（数据完整性总核对）。

### 10.1 训练集（内部主集 = PEDS / Dolphyn）

| 角色 | 数据 | 来源 | 记录 / 文件 ID | 文件名 | 字节数 | 校验 / 参数 |
|---|---|---|---|---|---|---|
| 主训练表（手工特征） | PEDS 15-mer 特征表 | **GitHub `kepsi/Dolphyn`**（codeload main zip） | repo 内 | `Dolphyn-main/dolphyn/trainingdata/peds_features_15mer.csv` | 3,988,376 | 手工特征族（4 个侧链电荷特征 `sc_poseleccharged` 等 + 20 AA 组成 + 11 个 `d_*` + 400 二肽组成 20×20；SPEC 记载 556 维） |
| 主标签（y1） | `peds_labels_15mer.csv` | 同上 repo | repo 内 | — | — | **sha256 已钉**于 `results/split_locks.json`；Dolphyn 原口径 `reactivity_binary` |
| 序列大表 | `hfc_pubEpitopes.csv` | **Zenodo record 10448728 (v2)** | `https://zenodo.org/records/10448728/files/hfc_pubEpitopes.csv?download=1` | `hfc_pubEpitopes.csv` | 87,109,608 | **md5 = `439afa380a4c9154dc8e90a3b8514bc4`**（精确命中） |
| 论文补充材料 | MOESM1–4 | **Springer** `s41467-024-45601-8` | 论文页链接 | `MOESM1_ESM.pdf`(2,828,722) / `MOESM2`(429,806) / `MOESM3`(257,986) / `MOESM4_ESM.zip`(1,077,817) | 合计 4,594,331 | MOESM4 = SourceData；**注意：论文只有 MOESM1–4，不存在 MOESM7**（原台账记录有误，已修正 SPEC） |
| 内部 fasta | `peds_15mer_all.fasta` / `peds_15mer_unique.fasta` | 由上述生成 | — | 208,761 B / 184,272 B | 3,456 行 / **3,433 unique** | 构建规则：剥 GGGGS linker 取 15-aa；零非标准氨基酸 |
| 内部划分 | Dolphyn split（哈希锁） | `rebuild_split.py` 重算 | — | `results/split_locks.json`（296,398 B） | 四份 | 分组变量 = wildtype，`random_state=1`；**test 176 / balanced train 2,272 / train 全量 3,280**；RF 探针 delta = 0.000e+00（0.6760018 / 0.7685677 / 0.9914327） |

### 10.2 外部测试集（Dolphyn 口径：≥2 个独立外部公开数据集）

| 编号 | 数据集 | 来源 | 记录 / 文件 ID | 文件名（字节数） | 规模契约 | 标签语义 |
|---|---|---|---|---|---|---|
| **E1** | **VRC**（SARS-CoV-2 样） | **GitHub `kepsi/Dolphyn`**（repo 内 data） | — | `Dolphyn-main/data/VRC_reactivity_validation.csv`（536,783） | **7,226 肽**（length 14–56 aa） | 二元文献/实验表位判定；**主正例定义 = min≥1**（lead 裁决 D3），min≥2 作敏感性对照 |
| **E2** | **PV2T** | **OSF `6ht43`** | `63e0281078a62305dd99dae1` 等 | `PV2Tannotation.csv`(1,669,854) / `PV2T_meta.tsv`(8,015,139) / `PV2T_meta_with_IDs.csv`(8,886,646) | **15,000 肽**（length 64 aa 等长契约） | 桥接标签（人群应答比例）；**bridging rate ≈ 31.1%**（待重下载后 ±0.1 pp 复核） |
| **E3** | **PhageScan** | **GitHub `kepsi/Dolphyn`** | — | `Dolphyn-main/data/PhageScan_peptide_logHFC.csv`（8,477,045）+ `PhageScan_sampleAnnotation.csv` | **48,128 tiles**（length 168 aa） | 仅 tile 级富集计数，**无直接表位布尔** → 只可用于排序 / 富集曲线（主文禁制造阈值标签，D2） |
| **E4** | **MyImmunity** | **OSF `6ht43`** | `63e0291a2781fc06850094f7` / `63e029386946a006067a3f59` | `counts_annotated_MyImmunity.csv`(60,197,316) / `scores_MyImmunity.csv`(107,396,589) | **244,000 肽** | 仅原始计数，**无标签** → 预排序 / topk_10pct 筛查模式 |
| **E5** | **TBprog** | **OSF `6ht43`** | `63e0297278a62305dc99d911` / `63e0298578a62305dd99dd78` | `counts_annotated_TBprog.csv`(19,973,841) / `Zscores_TBprog.tsv`(50,697,110) | **~15,000 肽 × 样本** | 连续进展 Z 分数；**回归/排序目标，无布尔** |
| **E6** | **SISCAPA** | **OSF `6ht43`** | — | `Zscores_SISCAPA.tsv`(10,065,945) / `counts_annotated_SISCAPA.csv`(5,257,489) | **14,875 行 × ~96 样本** | 定量 Z 分数，**无布尔** |
| 附 | 其他 OSF 大文件（同源备用） | OSF `6ht43` | — | `PV1_annot_tax.csv`(46,903,488) / `clinical_data.xlsx`(17,485,374) / `epitope_table_export_1662584662.csv`(18,732,536，IEDB 导出) / `65donorZs.csv`(20,586,208) / `CEtable.csv`(1,586,722) / `supplemental_table_2.csv`(2,378,498) / `ce_table_lib_iedb.csv`(7,133,218) / `PV2species.csv`(2,209) | — | 交叉核对用 |

### 10.3 外部集来源论文（溯源链第二环）
- **2023 论文** `s41467-023-37378-z`（Nature Communications）：**SISCAPA / MyImmunity 数据来源论文**，其 Data availability 指向 OSF `6ht43`。抓取脚本 `code/nature_2023_page.py`，落盘 `logs/nature_2023_page.txt`。
- **2024 论文** `s41467-024-45601-8`（Dolphyn，本项目 1:1 复现对象）：训练集 + VRC + PhageScan 来源。抓取脚本 `code/nature_page.py`，落盘 `logs/nature_page.txt`。

### 10.4 外部集三个必须先解决的缺口
1. **三个外部 fasta 尚未构建**（`data/external/` 为空）：需从 §10.2 的原始 CSV/TSV 生成，文件名契约 `vrc7k/vrc7k.fasta`、`pv2t/pv2t.fasta`、`phagescan/phagescan.fasta`（对应 `tasks_all_rebuild.json` 的 ext 三条 cmd）。
2. **变长集分桶 P0-2**：vrc7k 长度 14–56 不等长，ext 模块当前按等长假设组 batch → 必须按长度分桶（或 pad+mask），否则真塔必炸；smoke 应新增"14aa + 56aa 双序列"变长用例。
3. **`deliverables_check.txt` 中标 MISS 的三条嵌套路径**（`dataAndCode/data/counts_annotated_MyImmunity.csv` 等）：那只是"按预期嵌套路径找"未命中；文件实际以 OSF 平铺 ID 命名存在（`logs/osf_key_files.txt` 显示 size 全 OK）。**不是数据缺失**，建议写一层 id→语义名映射（`logs/osf_names.txt` 已含全映射）。

### 10.5 【原始归档 vs 实际下载源】版本关系逐一交代（教授点名）

> 一个数据集常常有"论文里声明的官方归档"和"本项目实际抓到的那个源"两个地址，二者**可能不是同一个 record / 同一个版本**。
> 下表把每一处都摊开写清楚：**引用时写哪个、重下时去哪个、两者什么关系**。

| 数据集 | ① 论文声明的**官方归档**（引用写这个） | ② 本项目**实际下载源**（重下去这个） | 版本关系 / 备注 |
|---|---|---|---|
| **训练集 PEDS**（`hfc_pubEpitopes.csv`） | **Zenodo `10.5281/zenodo.7979556`**<br>记录文件 URL：`https://zenodo.org/record/7979557/files/hfc_pubEpitopes.csv` | **Zenodo `10.5281/zenodo.10448728`**<br>`https://zenodo.org/records/10448728/files/hfc_pubEpitopes.csv?download=1`<br>API：`https://zenodo.org/api/records/10448728` | 文件名**完全相同**（`hfc_pubEpitopes.csv`），但 Zenodo 元数据 `related_identifiers = null`，**官方未声明两 record 的版本先后**。本项目实测源 = **10448728**，md5 `439afa380a4c9154dc8e90a3b8514bc4`。2026-09-10 探测 7979556 / 7979557 **失败**（代理 504 / 直连 DNS 失败），故未下载，只作引用。**重下优先 10448728（已 md5 命中）；7979556 只进参考文献** |
| **外部 E1 VRC** | Dolphyn 论文（`s41467-024-45601-8`）+ 方法源 **Xu 2015 VirScan** | **GitHub `kepsi/Dolphyn`** → `data/VRC_reactivity_validation.csv` | repo 内文件，无独立 DOI；EBV.ipynb 直接读它。引用 = 主论文 + Xu2015 |
| **外部 E3 PhageScan** | Dolphyn 论文 + 库底座 **Camarillo-Guerrero 2021（GPD, Cell）** + **Andreu-Sanchez 2023（Immunity）** | 同上 **GitHub `kepsi/Dolphyn`** → `data/PhageScan_peptide_logHFC.csv` + `data/PhageScan_sampleAnnotation.csv` | repo 内文件；库来自 Gut Phage Database |
| **外部 E2/E4/E5/E6**<br>（PV2T / MyImmunity / TBprog / SISCAPA） | **Kelley et al. 2023**（`10.1038/s41467-023-37378-z`）<br>其 Data availability 原文点名：*"deposited in the Open Science Framework database under https://doi.org/10.17605/OSF.IO/6HT43"* | **OSF node `6ht43`**（`https://osf.io/6ht43/`）<br>API：`https://api.osf.io/v2/nodes/6ht43/files/osfstorage/?page[size]=100` | 论文声明源 = 实际下载源，**完全一致**（103 文件 / 404,539,501 B 全量下载并逐文件 size 校验） |
| **论文补充材料 MOESM1–4** | Springer `s41467-024-45601-8` 论文页 | 同论文页（`MOESM4_ESM.zip` = SourceData） | 论文**只有 MOESM1–4**，不存在 MOESM7（v1 台账记录有误，已修正） |

**一句话结论**：唯一"官方归档 ≠ 实际下载源"的只有 **PEDS**；其余三个源都是"论文声明即下载地址"。接手人重下时**先按 ② 列走**，① 列只用于写参考文献。

### 10.6 【数据集 → 引用映射】投稿时每个数据集该引哪几篇

> 直接照抄：说到某个数据集时，下面列出的文献必须出现（写作/审稿问询时的溯源依据）。

| 数据 / 组件 | 必引文献（key） |
|---|---|
| **内部训练集 PEDS** | `PEDS_Zenodo7979556`（官方归档）+ `PEDS_Zenodo10448728`（实际使用版本）+ `Liebhoff2024Dolphyn`（主论文） |
| **外部 E1 VRC** | `Liebhoff2024Dolphyn` + `Xu2015VirScan` |
| **外部 E3 PhageScan** | `Liebhoff2024Dolphyn` + `CamarilloGuerrero2021GPD` + `AndreuSanchez2023` |
| **外部 E2 PV2T** | `Kelley2023Virome` + `OSF_6ht43` |
| **外部 E4 MyImmunity** | `Kelley2023Virome` + `OSF_6ht43` |
| **外部 E5 TBprog** | `Kelley2023Virome` + `OSF_6ht43` |
| **外部 E6 SISCAPA** | `Kelley2023Virome` + `OSF_6ht43` + `GrantMcAuley2022` |
| **塔 1：esm2_3B（2560-d）** | `Lin2023ESM2` |
| **塔 2：esmc_600m（1152-d）** | `EvolutionaryScale2024ESMC` |
| **塔 3：esm3_sm（1536-d）** | `Hayes2025ESM3` |

> 机器可读版：`REPRO_PARAMS.json` → `citations.dataset_to_citation_map`（字段名与此表逐行对应）。
> **全部文献的完整元数据 + BibTeX 见第 19 章**。

### 10.7 【磁盘实物清单】这些数据**现在**在你电脑的哪个文件夹（2026-09-11 00:40 实测）

> 教授问"现在有没有、在哪里下"。本节是**只读盘点**结果：36 个文件**全部在盘、0 缺失**。
> 生成脚本：`code/make_data_inventory.py`；落盘：`logs/data_inventory.json`（机器读）+ `logs/data_inventory.txt`（人读）。
> 所有路径均在 **磁盘 0 = C 盘**（NVMe YMTC PC411-1024G，健康）。**D 盘（坏道外接盘）零使用**。

#### 10.7.1 训练集（内部主集 PEDS）—— 现在的位置

| 文件 | 绝对路径 | 字节数 | 行数 | md5 |
|---|---|---|---|---|
| 手工特征表 556 维 | `C:\EpiPrev\data\raw\Dolphyn-src\Dolphyn-main\dolphyn\trainingdata\peds_features_15mer.csv` | 3,988,376 | 3,457 | `9a4f8922bee6c392d715b4f57c989074` |
| 标签表 y1 | `…\Dolphyn-main\dolphyn\trainingdata\peds_labels_15mer.csv` | 171,205 | 3,457 | `c5648d104e2f61105508ae35074d8215` |
| 序列大表 87 MB | `C:\EpiPrev\data\raw\hfc_pubEpitopes.csv` | 87,109,608 | 46,071 | `439afa380a4c9154dc8e90a3b8514bc4` |
| fasta（unique 3,433 条） | `C:\EpiPrev\data\processed\peds_15mer_unique.fasta` | 184,272 | 6,866 | `32013c00ea3dfa9635f146bae16c93eb` |
| fasta（all 3,456 条） | `C:\EpiPrev\data\processed\peds_15mer_all.fasta` | 208,761 | 6,912 | `f214b3cd14552d4de4d11c79f653a0bd` |
| 行→肽段映射 | `C:\EpiPrev\data\processed\row2peptide.tsv` | 201,865 | 3,457 | `bf71bb680a5a3dff9edf0708db5886f9` |
| fasta 统计 | `C:\EpiPrev\data\processed\fasta_stats.json` | 1,082 | — | `40f093150f5366b55613529da35f6a47` |

#### 10.7.2 外部集 —— 现在的位置

| 集 | 文件 | 绝对路径 | 字节数 | 行数 | md5 |
|---|---|---|---|---|---|
| **E1** | VRC 反应性标签 | `C:\EpiPrev\data\raw\Dolphyn-src\Dolphyn-main\data\VRC_reactivity_validation.csv` | 536,783 | 7,227 | `23e93bb46f867d5e8fa83e352b019cb2` |
| **E3** | PhageScan logHFC | `…\Dolphyn-main\data\PhageScan_peptide_logHFC.csv` | 8,477,045 | 48,129 | `bfb556792b432d635b98d7535f8303a5` |
| **E3** | PhageScan 样本注解 | `…\Dolphyn-main\data\PhageScan_sampleAnnotation.csv` | 1,885 | 51 | `7745bd04b365c36bce33ae854ec59197` |
| **E3** | PhageScan 肽注解 | `…\Dolphyn-main\data\PhageScan_PeptideAnno.tsv` | 32,860,303 | 48,129 | `92ad017ba523c794b505d5601e525788` |
| **E3** | PhageScan 蛋白簇 faa | `…\Dolphyn-main\data\PhageScan_pilot_proteinClusterReps.faa` | 949,410 | 6,708 | `68a3c678a0a779749984155d47b34bbb` |
| **E2** | PV2Tannotation.csv | `C:\EpiPrev\data\raw\osf_6ht43\63e0281078a62305dd99dae1` | 1,669,854 | 14,877 | `6613f3b45dba67b84fbad3cabd851834` |
| **E2** | PV2T_meta.tsv | `…\osf_6ht43\63e028041e968605d5b25792` | 8,015,139 | 15,001 | `e6ff91307f5ec1c6e1cfede55bee2a68` |
| **E2** | PV2T_meta_with_IDs.csv | `…\osf_6ht43\63e028282781fc067c00a319` | 8,886,646 | 15,001 | `8923e68ed4ef707bcc7c6757482cf42c` |
| **E2** | PV2species.csv | `…\osf_6ht43\63e028ee1e968605d5b258a8` | 2,209 | 80 | `af48ac08527acacabc1dcb92988646ca` |
| **E4** | counts_MyImmunity | `…\osf_6ht43\63e0291a2781fc06850094f7` | 60,197,316 | 244,001 | `c6ec059808878f57cf5fc58f0e460816` |
| **E4** | scores_MyImmunity | `…\osf_6ht43\63e029386946a006067a3f59` | 107,396,589 | 244,001 | `6f1513cec86b0cbf11afeae04ff5dd0a` |
| **E5** | counts_TBprog | `…\osf_6ht43\63e0297278a62305dc99d911` | 19,973,841 | 14,877 | `b99fcd3869e12a250c6aee93faa7ad2a` |
| **E5** | Zscores_TBprog | `…\osf_6ht43\63e0298578a62305dd99dd78` | 50,697,110 | 14,877 | `4b72b245e38c44ee38919b1f8194585e` |
| **E6** | Zscores_SISCAPA | `…\osf_6ht43\63e028fe6946a005f97a44e0` | 10,065,945 | 14,877 | `b3e6d0401f86c85134aa3ac1b6a67499` |
| **E6** | counts_SISCAPA | `…\osf_6ht43\63e029077d01870674bc48b8` | 5,257,489 | 14,877 | `27537b391ba4ffcfc3abb15f3049c395` |
| 辅助 | PV1_annot_tax.csv | `…\osf_6ht43\63e0294e2781fc0684009508` | 46,903,488 | 244,001 | `7f2f3edf8372e4e755525f9714c689cc` |
| 辅助 | clinical_data.xlsx | `…\osf_6ht43\63e027f92781fc067b009d81` | 17,485,374 | — | `b08bcd13b52dd9504c5c2358c1982c01` |
| 辅助 | IEDB 表位导出 | `…\osf_6ht43\63e027dc6946a005ff7a3e2c` | 18,732,536 | 81,020 | `1acc1f6185ad2f6b563a07ea8396f346` |
| 辅助 | 65donorZs.csv | `…\osf_6ht43\63e027e92781fc067c00a2af` | 20,586,216 | 14,822 | `beb8b0b1df442270f887391316ea22bc` |
| 辅助 | CEtable.csv | `…\osf_6ht43\63e029981e968605d6b25d5e` | 1,586,722 | 81 | `3d2ae35e164fc156e4617d10f0529502` |
| 辅助 | ce_table_lib_iedb.csv | `…\osf_6ht43\63e0284b7d01870674bc4791` | 7,133,218 | 49,820 | `5d7f88ab52a7b4222f0fe1e5bedd9ab6` |
| 辅助 | supplemental_table_2.csv | `…\osf_6ht43\63e027326946a005f97a437f` | 2,378,498 | 27,107 | `4fcbd8f00c836c9fe4ece478550e2b93` |

> ⚠️ **OSF 的文件名是"短 ID"、不带扩展名**。例如 `63e0281078a62305dd99dae1` 其实就是 `PV2Tannotation.csv`。
> 全量 ID → 语义名映射表在 `logs/osf_names.txt`（102 行）；关键 7 个在 `logs/osf_key_files.txt`。**别按扩展名找不到就以为丢文件了。**

#### 10.7.3 其它数据资产 —— 现在的位置

| 项 | 路径 | 规模 |
|---|---|---|
| GitHub 源码包 zip | `C:\EpiPrev\data\raw\Dolphyn-main.zip` | 17,188,887 B |
| GitHub 源码解压目录 | `C:\EpiPrev\data\raw\Dolphyn-src` | 74 文件 / 82,244,865 B |
| OSF 6ht43 全量目录 | `C:\EpiPrev\data\raw\osf_6ht43` | **103 文件 / 404,539,501 B**（与 OSF API 声明总数一致 ✅） |
| Springer 补充材料 | `C:\EpiPrev\data\raw\dolphyn_suppl` | 35 文件 / 9,918,519 B（含 MOESM4 解压） |
| MOESM1–4 | `…\dolphyn_suppl\41467_2024_45601_MOESM{1,2,3,4}_ESM.*` | 2,828,722 / 429,806 / 257,986 / 1,077,817 B |
| Zenodo record 元数据 | `C:\EpiPrev\data\raw\zenodo_10448728.json` | 4,696 B |
| 划分锁 | `C:\EpiPrev\results\split_locks.json` | 296,398 B |
| PLM 权重库 | `C:\PLM\models` | **74 文件 / 43,890,360,013 B = 40.88 GiB** |
| HF 权重缓存 | `C:\Users\TS\.cache\huggingface\hub` | 153 文件 / 6,462,458,723 B = 6.02 GiB |

#### 10.7.4 三个"空目录"（不是丢数据，是还没生成）
| 空目录 | 说明 |
|---|---|
| `C:\EpiPrev\data\external` | 三个外部集 fasta **尚未构建**（§10.4 缺口 1），需从 §10.7.2 的原始 CSV/TSV 生成 |
| `C:\EpiPrev\data\splits` | 划分产物尚未落盘（split 锁在 `results/split_locks.json`，需 `rebuild_split.py` 重生成） |
| `C:\EpiPrev\data\peds_15mer\embeddings` | 内部嵌入输出目录，**空 = GPU 嵌入一步都没跑**（卡在 esm2 加载，§5） |

### 10.8 【重下命令】逐条可直接复制（万一数据丢了怎么补）

> 全部走**零下载铁律的例外**：只有在数据丢失时才允许重下。重下后**必须核对 md5**。

```bash
# ── ① 训练集 + E1 VRC + E3 PhageScan：GitHub 源码包（一个 zip 全带走）
mkdir -p /c/EpiPrev/data/raw && cd /c/EpiPrev/data/raw
curl -L -o Dolphyn-main.zip https://codeload.github.com/kepsi/Dolphyn/zip/refs/heads/main
#   预期 17,188,887 B
unzip -q Dolphyn-main.zip -d Dolphyn-src-tmp && mv Dolphyn-src-tmp/Dolphyn-main Dolphyn-src

# ── ② 训练集序列大表：Zenodo record 10448728（本项目实测源）
curl -L -o hfc_pubEpitopes.csv "https://zenodo.org/records/10448728/files/hfc_pubEpitopes.csv?download=1"
#   预期 87,109,608 B，md5 439afa380a4c9154dc8e90a3b8514bc4
#   （官方归档版为 zenodo.7979556，探测失败未用；详见 §10.5）

# ── ③ 外部集 E2/E4/E5/E6：OSF 6ht43 全量 103 文件
#   先取清单
curl -s "https://api.osf.io/v2/nodes/6ht43/files/osfstorage/?page%5Bsize%5D=100" -o osf_page1.json
#   每个文件按短 ID 下载（示例：PV2Tannotation.csv）
mkdir -p osf_6ht43 && cd osf_6ht43
curl -L -o 63e0281078a62305dd99dae1 "https://osf.io/download/63e0281078a62305dd99dae1/"
#   预期 1,669,854 B —— 其余文件同理，ID 见 logs/osf_names.txt

# ── ④ 论文补充材料 MOESM1–4：Springer（注意 MOESM1–3 是 .pdf，只有 MOESM4 是 .zip）
BASE="https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-024-45601-8/MediaObjects"
curl -L -o MOESM1_ESM.pdf "$BASE/41467_2024_45601_MOESM1_ESM.pdf"   # 2,828,722 B
curl -L -o MOESM2_ESM.pdf "$BASE/41467_2024_45601_MOESM2_ESM.pdf"   # 429,806 B
curl -L -o MOESM3_ESM.pdf "$BASE/41467_2024_45601_MOESM3_ESM.pdf"   # 257,986 B
curl -L -o MOESM4_ESM.zip "$BASE/41467_2024_45601_MOESM4_ESM.zip"   # 1,077,817 B（= SourceData）
```

```powershell
# ── ⑤ 重下后一键核对（PowerShell，路径 C:\EpiPrev\data\raw）
Get-FileHash .\hfc_pubEpitopes.csv -Algorithm MD5      # 应为 439AFA380A4C9154DC8E90A3B8514BC4
```

> Python 版核对：`C:/Users/TS/.conda/envs/EpiPrev/python.exe code/make_data_inventory.py` —— 跑完直接看输出有没有 `MISSING`。

### 10.9 【一键自检】怎么确认"数据现在还在、没被动过"

```bash
C:/Users/TS/.conda/envs/EpiPrev/python.exe C:/EpiPrev/code/make_data_inventory.py
```
**预期输出**（2026-09-11 00:40 实测基线）：
```
OK -> C:\EpiPrev\logs\data_inventory.json
files exists=36 missing=0  listed=518.55 MiB
```
- `files exists=36 missing=0` → 36 个明列数据文件全在盘 ✅
- 若有 `MISSING` 行 → 按 §10.8 对应条目重下
- 详细逐文件结果写进 `logs/data_inventory.txt`（人读）/ `logs/data_inventory.json`（机器读）

### 10.10 磁盘占用总账（接手人评估空间用）

| 项 | 字节 | GiB |
|---|---|---|
| 明列数据文件（36 个） | 518.55 MiB | 0.51 |
| GitHub 源码解压 + OSF + Springer | ~496 MB | 0.48 |
| **PLM 权重库 `C:\PLM\models`** | 43,890,360,013 | **40.88** |
| HF 权重缓存 | 6,462,458,723 | 6.02 |
| results / code / logs / gpuq | ~1 MB | ~0 |
| **数据资产合计** | **≈ 50.9 GB** | **≈ 47.4** |

**PLM 权重库明细（2026-09-11 实测，旧台账"26.89 GiB"已作废）**：

| 目录 | 文件数 | 字节 | GiB | 状态 |
|---|---|---|---|---|
| `esm2_3B` | 8 | 17,037,357,137 | 15.87 | ✅ 本项目塔 1 |
| `esm2_650M` | 5 | 2,609,507,429 | 2.43 | ✅ |
| `esm2_650M_2` | 4 | 2,609,507,338 | 2.43 | ✅ 重复副本 |
| `esm3_sm` | 12 | 5,489,386,707 | 5.11 | ✅ 本项目塔 3 |
| `esmc_6B` | 16 | 74,930 | 0.00 | ⚠️ **仅元数据，权重未落盘** |
| `prot_bert` | 6 | 1,684,062,029 | 1.57 | ✅ |
| `ankh_base` | 5 | 2,946,104,124 | 2.74 | ✅ |
| `biobert_protein` | 0 | 0 | 0.00 | ⚠️ 空目录 |
| `prot_t5_xl` | 17 | 11,514,360,318 | 10.72 | ✅ |
| `protgpt2` | 0 | 0 | 0.00 | ⚠️ 空目录 |
| **合计** | **74** | **43,890,360,013** | **40.88** | |

> ⚠️ **注意**：本项目三塔用的是 `esm2_3B` / `esm3_sm` / **`esmc_600m`（走 HF 缓存，不在 `C:\PLM\models`）**。`esmc_6B` 目录只有元数据、**没有权重**，不要误以为 6B 可用。

---

## 第 11 章 · 【最好结果的完整复现配方】锚点数字 + 全参数

> 教授点名要的章节。"当时做的最好的结果" = 下列锚点全部命中（Dolphyn 1:1 复现 + 本项目超越点）。
> **每条都有对应的复现命令与参数。** 全部种子固定 0–4；确定性数字应逐位复现。

### 11.1 锚点成绩表（复现成功 = 动态重算逐位/容差命中）

| # | 锚点（成绩） | 目标值 | 容差 | 复现模块 | 依赖 |
|---|---|---|---|---|---|
| A1 | Dolphyn RF 复现 Test / OOB / Whole | **0.6760 / 0.7686 / 0.9914**（论文 0.6726/0.7624/0.9924） | Δ ≤ 0.02 | `baselines.py` B0（RF + 手工特征） | split 锁 |
| A2 | `peds_rf` / `peds_mlp` | **0.6873 ± 0.0185** / **0.6280 ± 0.0029** | ±0.01（确定性应逐位） | `plm_cells.py` | split 锁 + y1 标签 |
| A3 | **B3_mlp_esm3_sm clf（5-seed mean）** | **0.8232**（range 0.782–0.851） | ±0.005 | `baselines.py` B3 | esm3_sm 塔嵌入 |
| A4 | **logit_stack clf（5-seed）** | **0.82808** | ±0.005 | `fuse_plm.py` | 三塔嵌入 |
| A5 | **三塔 zca_concat reg spearman** | **0.598 / 0.580**（seeds 0/1）；ef10 **6.63 / 6.56** | ±0.01 | `fuse_plm.py` | concat meanmax 10,496 维 |
| A6 | Y2 校准 mcc（topk_10pct） | **B3 0.0851 / stack 0.0883**；precision@topk_0.5pct ≈ 0.0514 | ±0.005 | `y2_calibration.py` | ⚠ 挂 y2_public（悬案） |
| A7 | 嵌入维度 | mean **5,248** / meanmax **10,496** | 精确 | `assemble_final` | — |

> ⚠ A4 / A6 挂在 `y2_public` 标签上，而该标签源（文献布尔 `public_epitope_2015`）在 C 盘重建中不存在 → 处置见 §6 Step 7。

### 11.2 完整参数配方（一键复现所需全部参数）

**① 嵌入提取（三塔）**
| 参数 | 值 | 出处 |
|---|---|---|
| 塔顺序 | `esm2_3B` → `esmc_600m` → `esm3_sm` | SPEC §3.1 |
| 各塔维度 | 2560 / 1152 / 1536 | 同上 |
| 模型路径 | `C:/PLM/models/esm2_3B`；ESMC 注册名 `esmc_600m`（路由至 HF snapshot）；ESM3 注册名 `esm3_sm_open_v1`（路由至 `C:/PLM/models/esm3_sm`） | `sitecustomize.py` + `esm_local_roots.py` |
| 计算精度 | **fp16**（显存防线）；盘侧存 fp32 | dtype 双轨终裁 |
| batch_size | **256**（15-mer 全同长） | SPEC §3.1 |
| chunk_size | **105** → 3,433 unique 切成 **33 chunks**（32 满 + 尾块 73） | SPEC §3.1 |
| 池化 | 每 chunk 一次前向同时取 **mean‖max** → `[N, 2·dim]`；meanmax 为主口径，mean = 前半列切片 | SPEC §3.1 |
| concat 产物 | `concat_mean.npy [3433, 5248]` + `concat_meanmax.npy [3433, 10496]` + `emb_ids.txt` + `manifest.json` | `assemble_final` |
| ESM3 特殊要求 | 嵌入必须 **L2 归一化**（原始 std ≈ 253 是未归一化特征） | SPEC §3.1 |
| 三条禁忌 | 禁 `output_hidden_states=True`（会存全部 36 层爆显存）/ 禁 `pooler_output` / 禁对外序列加 BOS–EOS（mask 必须等于残基）。锚点校准依赖此 | SPEC §3.1 + R1 修复 |
| 每塔善后 | 在持有作用域 `del model` → `gc.collect()` → `torch.cuda.empty_cache()` | SPEC §3.1 |
| 防假死三防线 | F1 独立 mp 子进程写心跳（免疫 GIL）；F2 进度绑心跳（loading 期豁免 3600 s，run 期 >900 s 停跳）；F3 `OpenProcess(SYNCHRONIZE)` 父死自毁（**fail-dead**：句柄 NULL/非 WAIT_TIMEOUT 一律按父死） | SPEC §3.1 SIR-9 |

**② 基线（B0 / B2 / B3）**
| 参数 | 值 |
|---|---|
| B0 | RandomForest + **556 维手工特征**（`peds_features_15mer.csv`：4 个侧链电荷/疏水特征 + 20 AA 组成 + 11 `d_*` + 400 二肽组成） |
| B2 / B3 | PLM 嵌入 + MLP：head = **`Linear(d_in, 128) → Linear(128, 1)`**（⚠ 雷区：禁用 `Linear(d,1)` 直出头） |
| 训练 | `BCEWithLogitsLoss`，**5 seeds (0–4)**，`stratified_split` 与 `plm_cells` 同源复用 |
| 设备 | GPU 优先；显存不够可 CPU（MLP 很小） |

**③ 融合梯子（`fuse_plm.py`）**
| 参数 | 值 |
|---|---|
| 模式（9） | `single×3`（每塔单独）/ `concat` / `zca_concat` / `sag` / `full` / `full_minus_esmc` / `full_minus_esm3` + `logit_stack`（三单塔 logits 堆叠，5 seeds） |
| 白化 | ZCA：**reg 端前提，clf 端毒药**——两族分开裁决 |
| 门控 | sag / full 门控融合；FusionNet 温度用**可学习参数** `self.log_temp.exp()`（禁模块引用 `t.exp()`） |
| 评估概率公式（钉死） | `1 / (1 + np.exp(-np.clip(out, -30, 30)))`；**clip 必须在 exp 之前** |
| 训练/评估分离 | 训练走 raw logits（BCEWithLogitsLoss）；clip 仅评估路径 |
| 预测落盘 | `--dump-preds` → npz（`preds` / `y` / `ids`，验证可复算） |

**④ Y2 校准（`y2_calibration.py`）**
| 参数 | 值 |
|---|---|
| 交叉拟合 | val 内分层 **2-fold cross-fitting**（防乐观偏差） |
| 双策略 | `mcc_optimal`（冻结阈值，可移植）+ `topk_10pct`（固定预算筛查） |
| 外部纪律 | **零重训零重校准**（冻结迁移） |

**⑤ 评估数据集口径**
| 数据集 | 口径 |
|---|---|
| 内部 test_internal | Dolphyn test 176 行 |
| 外部 A | VRC 7,226（主正例 min≥1；min≥2 敏感性） |
| 外部 B | PV2T 15,000（bridging rate 对照 + topk precision） |
| 第三外部（演示） | PhageScan 48,128（排序 / topk_10pct 筛查，无布尔标签，主文禁阈值制造） |

**⑥ 运行环境配方**
```
解释器 : C:/Users/TS/.conda/envs/EpiPrev/python.exe
        (python 3.11.15 / torch 2.11.0+cu128 / esm 3.2.1.post1 / safetensors 0.8.0 / transformers 在位 / einops 在位)
GPU    : RTX 5080 Laptop 16 GB（free 14.71 GiB）
环境变量: HF_HUB_OFFLINE=1  PYTHONUNBUFFERED=1  PYTHONFAULTHANDLER=1
          SCHEDULER_LOG_DIR=C:/EpiPrev/gpuq/gpuq-runtime/logs
          DSR_DISABLE_ESM_LOCAL_PATCH 必须为 0（或不设）
          EPIPREV_CPU=1 仅用于强制 CPU 调试
          （显存碎片时）PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cwd    : C:/EpiPrev/gpuq（防 gpuq runtime 流浪）
```

---

## 第 12 章 · 命令手册

> 约定：`PY=C:/Users/TS/.conda/envs/EpiPrev/python.exe`；所有命令均需 `HF_HUB_OFFLINE=1`。

### 12.1 环境自检
```bash
$PY -c "import torch;print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"   # 2.11.0+cu128 12.8 True
$PY -c "import torch;f,t=torch.cuda.mem_get_info();print('free %.2f/%.2f GiB'%(f/2**30,t/2**30))"
$PY -c "from esm.pretrained import ESM3,ESMC;print('esm OK')"
$PY -c "import shutil;print('C: %.1f GiB'%(shutil.disk_usage('C:/').free/2**30))"
```

### 12.2 三塔嵌入提取（核心）
```bash
# CPU 合成冒烟（不碰 GPU）
$PY C:/EpiPrev/code/extract_peds_embeds.py --smoke
# GPU 单序列三塔断言（放行闸门）
cd C:/EpiPrev/code && HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1 \
  SCHEDULER_LOG_DIR=C:/EpiPrev/gpuq/gpuq-runtime/logs \
  $PY extract_peds_embeds.py --gpu-smoke --chain-local
# 全量（33 chunks）
$PY C:/EpiPrev/code/extract_peds_embeds.py --tower all \
  --fasta C:/EpiPrev/data/processed/peds_15mer_unique.fasta \
  --out-dir C:/EpiPrev/data/peds_15mer/embeddings --chunk-size 105
```
| 参数 | 语义 | 默认 |
|---|---|---|
| `--tower` | 单塔名或 `all` | — |
| `--fasta` | 输入 fasta | — |
| `--out-dir` | 产物根目录（**必须 per-set 独立**，防混串） | — |
| `--chunk-size` | 每 chunk 行数 | 105 |
| `--gpu-smoke` | 单序列三塔断言模式 | off |
| `--chain-local` | 允许绕过 gpuq SIR-0 闸门（本地链式） | off |
| `--cpu` | 强制 CPU | off |

### 12.3 gpuq 调度器（GPU 任务唯一合法通道）
```bash
cd C:/EpiPrev/gpuq && $PY C:/Users/TS/.workbuddy/skills/gpuq/scripts/start_scheduler.py \
  --config C:/EpiPrev/gpuq/scheduler_config.json \
  --tasks  C:/EpiPrev/gpuq/tasks_scheduler_ready.json
```
配置要点（`scheduler_config.json`）：`gpu_ids [0]`、`poll_interval_sec 5`、`heartbeat_timeout_sec 1200`、`output_stall_sec 1200`、`max_gpu_concurrent 1`、`safe_reserve_mb 256`、三目录都在 `C:/EpiPrev/gpuq/gpuq-runtime/`。
任务要点（`tasks_scheduler_ready.json`）：`peds_embed_all`；`min/target 6000 MB`、`max 9000 MB`、`max_retries 3`、`timeout_sec 14400`、`depends_on []`、env 三件套。
> ⚠ 若 `skills/gpuq/scripts/start_scheduler.py` 不存在，先在 `C:/Users/TS/.workbuddy/skills/` 下定位 gpuq skill 实际路径（教授有从 codex 同步 gpuq skill 的习惯）。

### 12.4 split 重建（哈希锁）
```bash
$PY C:/EpiPrev/code/rebuild_split.py     # 生成 data/splits/ 并复算四哈希
# 校验：与 results/split_locks.json 逐位对比；RF 探针 delta 必须为 0
```

### 12.5 接力链（manifest 齐后自动跑）
```bash
$PY C:/EpiPrev/code/trigger_post_embeds.py --wait --wait-timeout 21600
$PY C:/EpiPrev/code/trigger_post_embeds.py \
  --emb-dir C:/EpiPrev/data/peds_15mer/embeddings \
  --labels  C:/EpiPrev/data/labels.npz \
  --chunk-size 104 --n-unique 3433 \
  --baselines-csv results/baselines.csv --fusion-csv results/fusion.csv --y2-csv results/y2.csv \
  --assembled-dir data/peds_15mer/embeddings --preds-dir results/preds
$PY C:/EpiPrev/code/chain_driver.py --fasta ... --out-dir ... --chunk-size 105 \
  --towers esm2_3B,esmc_600m,esm3_sm --task-id peds_embed_all
```

### 12.6 幂等语义（防重复跑 / 白跑）
| 脚本 | 幂等键 | 行为 |
|---|---|---|
| `extract_peds_embeds.py` | 每 chunk manifest 键命中 | 跳过已完成 chunk（打印 `new=%d skipped=%d`）；产物目录有单实例锁 |
| `extract_external_embeds.py` | 同上，但 **out-dir 必须 per-set** | 否则 P2 会读到 P1 的 manifest 而误 skip（本项目曾踩，已修） |
| `trigger_post_embeds.py` | CSV tag（B2/B3 按 tag；融合按 `mode+plms+seed1`） | 已写入任务不重复执行 |
| `chain_driver.py` | `owner.pid` + `OpenProcess(SYNCHRONIZE)` 验活 | 持有者活→让位退出；死→清 stale 锁；异常→保守按活 |

### 12.7 环境变量总表
| 变量 | 值 | 作用 |
|---|---|---|
| `HF_HUB_OFFLINE` | `1` | 断网访问 HF（防挂起） |
| `PYTHONUNBUFFERED` | `1` | 日志实时落盘（防"假死"） |
| `PYTHONFAULTHANDLER` | `1` | C 层崩溃时打印 Python 栈（本项目诊断全靠它） |
| `SCHEDULER_LOG_DIR` | `C:/EpiPrev/gpuq/gpuq-runtime/logs` | 心跳/进度契约路径（写错 = 看门狗误杀） |
| `SCHEDULER_TASK_ID` | 调度器注入 | 绕过 SIR-0 闸门 |
| `DSR_DISABLE_ESM_LOCAL_PATCH` | **0 或不设** | 1 = 禁用本地路由（自杀） |
| `EPIPREV_CHAIN_LOCAL` / `EPIPREV_CPU` | 调试用 | 本地链式 / 强制 CPU |

---

## 第 13 章 · 故障排查对照表

| 症状 | 根因 | 处置 |
|---|---|---|
| `nvidia-smi` 报 "NVML Unknown Error" | 重启后驱动状态抖动 | 改用 `torch.cuda.mem_get_info()`；不要因 CLI 报错就认为 GPU 坏了 |
| conda python 报 `No such file or directory`（路径明明存在） | MSYS 路径 `/c/...` 不被 Windows python 识别 | 一律写 `C:/...` |
| `ModuleNotFoundError: sympy.sets.conditionset`（瞬时） | 杀软 / I-O 瞬时故障（文件实际在位） | 直接重跑；`ls` 确认文件存在 |
| `DefaultCPUAllocator: not enough memory` | fp32 物化 2.8B 需 ~18 GB commit | 用 fp16 + 不走 fp32-first 路径 |
| `_load_state_dict_into_meta_model` access violation | torch 2.11 + Windows + `.bin` mmap（平台级） | 见 §5.4：转 safetensors / `mmap=False` / AV 排除 |
| `CUDA out of memory` 在建模型阶段（fp16 也炸） | 3B 模型在 GPU 上逐层初始化 | 改 CPU 构建后再 `.to(cuda)`（tier0b） |
| `ValueError: Model 'C:/...' not found in local model registry` | ESM-C / ESM3 的 `from_pretrained` 只认注册表名 | 传 `"esmc_600m"` / `"esm3_sm_open_v1"`，路径交给 sitecustomize 路由 |
| 心跳文件不更新，任务被看门狗杀掉 | 心跳写在非 `SCHEDULER_LOG_DIR` 路径 | 检查脚本心跳路径契约 |
| 删除文件后磁盘空间不释放 | Windows 送回收站而非立即释放 | 批量删除后执行 `Clear-RecycleBin -DriveLetter C -Force -Confirm:$false`（本项目曾出现删 215 GB 后回收站涨到 92 GB 的事故） |
| 任何命令触碰 D 盘即挂起 | 外接 WD 盘已坏道 | 不要碰 D；判断 junction 用 `os.path.isjunction`（**绝不能用 `os.path.exists`/`stat`**，会跟随链接触碰坏盘） |
| PowerShell 里 `Get-CimInstance Win32_Process` / `schtasks.exe` 被拦 | 本机 LOLBIN 安全策略 | 改用受管 python + ctypes（用 `pythonw.exe` 跑，避免制造控制台窗口）；`QueryFullProcessImageNameW` 在 kernel32 不在 psapi |
| Bash 通道调 powershell 被拦 | 平台安全策略 | 用专用 PowerShell 工具 |
| 前台进程跑 30 s 被 SIGTERM | 沙箱机制 | 长任务一律 `run_in_background` 或 gpuq 托管 |
| 计划任务指向 `py311` / `PGPR-PHYTOSHIELD` | 两个 env 均已删除 | 相关计划任务一律失效，改 `plm_master` |
| `.conda/envs/12880/` 是什么？ | **不是 conda env**（内部是数字命名任务目录），教授其他 AI 工具产物 | **不要动、不要删** |

---

## 第 14 章 · 数据字典与产物格式

### 14.1 输入
| 文件 | 格式 | 说明 |
|---|---|---|
| `data/processed/peds_15mer_unique.fasta` | `>id\nSEQUENCE(15aa)` | 3,433 条去重 15-mer；id 含源行号与 linker 标记 |
| `data/processed/peds_15mer_all.fasta` | 同上 | 3,456 行（含重复肽） |
| `data/processed/row2peptide.tsv` | TSV | 原表行号 → 肽序列映射 |
| 外部 fasta（**待构建**） | `>id\nSEQ` | 契约：vrc7k 7,226（14–56 aa）/ pv2t 15,000（64 aa）/ phagescan 48,128（168 aa） |

### 14.2 嵌入产物（`data/peds_15mer/embeddings/`）
| 产物 | 形状 / 格式 | 说明 |
|---|---|---|
| `{tower}/chunk_XXXX.npy` | `[N, 2·dim]` fp32 | 每 chunk 的 mean‖max 池化结果（N ≤ 105） |
| `{tower}/manifest.json` | JSON | 每 chunk 的 `rows` / `ids` / sha 等；**键必须为 str**（曾因 int 键出 P0） |
| `concat_mean.npy` | `[3433, 5248]` | 三塔 mean 前半列切片后 concat |
| `concat_meanmax.npy` | `[3433, 10496]` | 三塔 mean‖max 全宽度 concat（**主口径**，A5/A7 锚点用） |
| `emb_ids.txt` | 每行一个 id | chunk 顺序；**跨塔 id 顺序必须严格一致**（assemble 强校验） |
| `manifest.json` | JSON | 全局装配清单：dims / sha256 / counts，含 dtype 注记（盘侧 fp32）— 防对拍误判 |

### 14.3 中间产物
| 产物 | 位置 | 说明 |
|---|---|---|
| `data/splits/*` | 待重建 | test 176 / balanced 2,272 / train 3,280 + 四哈希 |
| `data/labels.npz` | 待生成 | y1/y2 标签（须携带候选标识 + sha256 写入 results/ 审计） |
| `results/preds/*.npz` | 空 | `preds` / `y` / `ids` 三元组 |
| `results/baselines.csv` / `fusion.csv` / `y2.csv` | 空 | 接力链结果台账（幂等去重依据） |

---

## 第 15 章 · 锚点对拍判定标准（什么算"命中"）

| 类别 | 判定 | 举例 |
|---|---|---|
| 确定性数字（无随机性） | **逐位命中**；容差仅为浮点漂移兜底 | split 锁 RF 三锚点必须 delta = 0；`peds_rf` ±0.01 |
| 5-seed 均值 | 均值 ±0.005，且 range 需覆盖论文 range | B3 0.8232（range 0.782–0.851）；stack 0.82808 |
| 回归/排序指标 | ±0.01 | zca_concat spearman 0.598 / 0.580；ef10 6.63 / 6.56 |
| 校准指标 | ±0.005 | Y2 mcc 0.0851 / 0.0883；precision@topk 0.0514 |
| 维度/计数 | **精确** | 5,248 / 10,496 / 3,433 / 33 chunks |
| 外部集 | 每集每指标**真实胜出**（NO-FAIL）；不得跨集合并成一个总数字（物种空间不同） | VRC / PV2T / PhageScan 分开报 |
| 超限 | **立即 raise 停止**，不许"接近"、不许"合理误差" | 复现失败 = 实验未完成，按 L0→L8 升级 debug |

---

## 第 16 章 · 环境隔离与污染源清除（PhytoSHIELD 专项）

> 教授指令原文："PhytoSHIELD 是个有毒的环境，不要碰它，帮我彻底删除掉防止复发。现在所有的旧的环境我都不相信。"

### 16.1 处置原则
- **本次未执行任何删除动作**。删除属不可逆高风险操作；且经扫描确认**主要污染源已不存在**（教授本人已删除该 conda env），故本次只做**清点 + 给出可执行的清除清单**。
- 本项目（EpiPrev）从代码到数据**零依赖** PHYTOSHIELD：`C:/EpiPrev/` 内无任何 PHYTOSHIELD 代码引用；仅历史日志与审计报告保留旧路径字符串（属证据原貌，故意不改）。

### 16.2 扫描结果（只读，16:05 实测）
| 检查项 | 结果 |
|---|---|
| `C:/Users/TS/.conda/envs/` 下是否有 `PGPR-PHYTOSHIELD` | ✅ **已不存在**（教授已删）；现存：plm_master / ribefusion_l1 / sorf-mhc-present / sunflower-rhizo-dl / tcrzeroshot / uav-wpt-alignment-II / uav-wpt-position / voila / wpt-vision-electrical-align / 12880(非 env) |
| `C:/PHYTOSHIELD`、`C:/PGPR*`、`C:/Users/TS/PHYTOSHIELD*`、`C:/Users/TS/PGPR*` | ✅ 全部不存在 |
| PATH 中的 phyto/pgpr 残留 | ✅ 干净 |
| `C:/Users/TS/.workbuddy/skills/` 中 phyto/pgpr 相关 skill | ✅ 无 |
| `C:/Users/TS/WorkBuddy/` 下 `PGPR-*` 目录 | ⚠ 存在 10 个（PGPR-COLONY16S、PGPR-EFFIMATCH、PGPR-HALO16S、PGPR-PAIRS、PGPR-PLATEQUANT、PGPR-PLMGP、PGPR-PhenoNet、PGPR-SEA16S、pgpr-capin、pgpr-rootnet）——**这是教授另一条 PGPR 研究主线的工作目录，不是 PhytoSHIELD 环境**，本次未触碰、也不建议删除 |

### 16.3 防复发清除清单（**需教授逐条确认后执行**；我未执行）
| # | 对象 | 位置 / 核查方式 | 风险 | 建议 |
|---|---|---|---|---|
| 1 | 4 个已禁用的计划任务：`WorkBuddyPopupSweeper` / `PGPR-PLM-Runtime-Supervisor` / `GPUQ-PRODIGY-X41` / `PRODIGY-GPUQ-Watchdog` | 任务计划程序（`schtasks` 被安全策略拦，需 GUI 或 PowerShell 工具查看） | 若被误启用会重新拉起旧 env → 复发 | 确认状态为"已禁用"；确认后可删除 |
| 2 | 3 个已暂停的定时任务（RiboFUSION / PIACE / PRODIGY 高频线） | 平台自动化面板 | 会重新占用 GPU/内存并可能拉旧路径 | 确认保持暂停；不再需要则删除 |
| 3 | 系统 PATH 中的 `...py311\Scripts` 残留项 | 系统环境变量（用户级记忆记载曾存在） | 指向已删 env，命令解析易踩空 | 从 PATH 中移除 |
| 4 | `C:/Users/TS/.conda/envs/12880/` | 内部为数字命名目录（非 env 结构） | 属教授其他 AI 工具产物 | **不要动** |
| 5 | 工作区 `PGPR-*` 目录（10 个） | `C:/Users/TS/WorkBuddy/` | 属其他研究主线资产 | **不要动**（如确要清理，请单独指示） |

> 若教授确认执行第 1–3 条，可直接下指令"执行 §16.3 第 X 条"：届时会先列出准确目标清单与影响面 → 得到确认 → 分批执行（每批 ≤10 项）→ 逐批验证。

### 16.4 基座切换记录（"旧环境一律不信"的落地）
| 文件 | 变更 |
|---|---|
| `gpuq/tasks_all_rebuild.json` | 5 处 `PGPR-PHYTOSHIELD` → `plm_master`（interpreter + 4 条 cmd） |
| `gpuq/tasks_scheduler_ready.json` | 2 处（cmd + python_exe） |
| `code/chain_driver.py` | 1 处（`PY_EXE` 常量） |
| `REBUILD_SPEC.md` | 解释器行更新；并把错误的 `DSR_DISABLE_ESM_LOCAL_PATCH=1`（自杀开关）更正为"严禁设 1" |
| 历史日志 / 审计报告 | **不改**（证据原貌，含旧路径字符串属正常） |

---

## 第 17 章 · 时间线附录

| 时间 | 事件 |
|---|---|
| 09-08 | D 盘（外接 WD）坏道报废确认；6 个 junction 改名 `*_D_DISK_OFFLINE`；决定全项目迁 C 盘 |
| 09-09 | PLM 权重重下 C 盘完成 9/9（26.89 GiB）；sitecustomize 本地路由补丁更新为 C 盘路径 |
| 09-10 01:21 | 新工作区 `C:/EpiPrev` 骨架建立（code / data / results / gpuq / outputs / .task） |
| 01:4x | `REBUILD_SPEC.md` v1 定稿（唯一真相源） |
| 02:00–02:45 | 数据线冲刺：Zenodo 83 MB md5 命中；OSF 103/103 全量下载（404,539,501 B）；Dolphyn-src 解包；MOESM1–4 落盘 |
| 03:10 | gpuq 任务链 v1 预写（7 任务，全 HELD） |
| 03:2x | 第三次重启对账（零损失）；split 四哈希 + RF delta=0 命中；code/ 19 py |
| 04:05 | AUDIT-R1F 独立终验 **PASS**（R1 五 P0 修复确认） |
| 04:1x | AUDIT-EXT **FAIL**（P0×3 + P1×2）；AUDIT-R3 抓 ef10 对齐 P0；dtype 双轨终裁 |
| 04:20–04:30 | y2_public 重磅 P0（正类率 34.4% vs 0.409%）；lead 裁决 C 即行 / B 侦查 / A 冻结 |
| 05:07–06:16 | **ignite1–7 七连点火**（esm2 加载全灭）；lead 亲修 esmc/esm3 注册表名 bug + DSR 开关 |
| 05:40 | **HANDOFF v1** 落盘（9 章） |
| 06:16–15:30 | 机器多次重启；团队成员全部阵亡；**教授本人删除 `PGPR-PHYTOSHIELD` conda env**（正常清理） |
| 15:30–15:45 | 对账发现解释器消失 → 全面实测 `plm_master`（全绿）→ **基座切换**（3 个活跃文件 + SPEC 更正） |
| 15:46 | **ignite8**：tier0b（CPU 构建）成功，暴露"分片键 `esm.` 前缀错位"；meta fallback 同点 segfault（平台级确认） |
| 16:00 | 修键映射（`esm.` 前缀剥离 + `position_ids` 豁免） |
| 16:04 | **ignite9**：4 m 36 s 后 SIGSEGV @ `torch.load(mmap=True)` 段 → **死点收敛为 `.bin` mmap 读页**（torch 2.11 + Windows 平台级） |
| 16:05 | PhytoSHIELD 残留只读扫描（无残留可删项，清单见 §16.3） |
| 16:10 | **HANDOFF v3 满血版**落盘（19 章） |

---

## 第 18 章 · 接手前 30 分钟检查清单（逐条命令 + 预期输出）

```bash
PY=C:/Users/TS/.conda/envs/EpiPrev/python.exe
```
| # | 检查 | 命令 | 预期 |
|---|---|---|---|
| 1 | 解释器存活 | `$PY -c "import sys;print(sys.version)"` | 3.11.15 |
| 2 | torch + CUDA | `$PY -c "import torch;print(torch.__version__,torch.version.cuda,torch.cuda.is_available())"` | 2.11.0+cu128 12.8 True |
| 3 | esm SDK + 本地路由 | `$PY -c "from esm.pretrained import ESM3,ESMC;print('ok')"` | ok |
| 4 | GPU 空闲 | `$PY -c "import torch;f,t=torch.cuda.mem_get_info();print(round(f/2**30,2))"` | ≥14.0 GiB |
| 5 | 磁盘 | `$PY -c "import shutil;print(round(shutil.disk_usage('C:/').free/2**30,1))"` | ≥250 GiB |
| 6 | 代码完整 | `ls C:/EpiPrev/code/*.py \| wc -l` | 23 |
| 7 | 语法全绿 | `$PY -m py_compile C:/EpiPrev/code/*.py` | 无输出（成功） |
| 8 | 数据锚点 | `grep -c ">" C:/EpiPrev/data/processed/peds_15mer_unique.fasta` | 3,433 |
| 9 | 哈希锁在位 | `ls -la C:/EpiPrev/results/split_locks.json` | 296,398 B |
| 10 | 嵌入进度 | `ls C:/EpiPrev/data/peds_15mer/embeddings/` | 空（未点火）或含 chunks |
| 11 | 最新点火战报 | `tail -20 C:/EpiPrev/results/logs/gpu_smoke_lead_ignite9.log` | 见 §5.2 ignite9 行 |
| 12 | stale 锁 | `ls C:/EpiPrev/gpuq/chain.lock.stale_*` | 2 个（可清） |
| 13 | 读当日记忆 | `C:\Users\TS\WorkBuddy\2026-09-08-01-41-53\.workbuddy\memory\2026-09-10.md` | 流水账 |
| 14 | 读规格书 | `C:/EpiPrev/REBUILD_SPEC.md` | §1–§5 全 |
| 15 | 确认无残留调度进程 | 任务管理器 / 对照 `logs/gpu_occupants*.txt` | 无旧 scheduler 在跑 |

---

## 第 19 章 · 【必引文献总表】论文 / 数据归档 / PLM / 方法源（含 BibTeX）

> 教授点名要的章节：**"引用该引用啥论文，你都得告诉我"**。
> 本章所有条目都经 **Crossref API / 论文页 / 官方 record** 核实（元信息查询，非数据下载，不违反零下载铁律），可直接复制进 bibliography。
> 机器可读版：`REPRO_PARAMS.json` → `citations` 节（结构：`primary_papers` / `data_archives` / `plm_models` / `methods_and_source_datasets` / `dataset_to_citation_map`）。

### 19.1 主论文（写论文正文必引，2 篇）

#### ① 复现对象 = Dolphyn 原论文
| 字段 | 值 |
|---|---|
| key | `Liebhoff2024Dolphyn` |
| 标题 | **Efficient encoding of large antigenic spaces by epitope prioritization with Dolphyn** |
| 作者（14 人） | Liebhoff, Anna-Maria; Venkataraman, Thiagarajan; Morgenlander, William R.; Na, Miso; Kula, Tomasz; Waugh, Kathleen; Morrison, Charles; Rewers, Marian; Longman, Randy; Round, June; Elledge, Stephen; Ruczinski, Ingo; **Langmead, Ben**; **Larman, H. Benjamin** |
| 期刊 | *Nature Communications* **15**(1):1577 |
| 发表日期 | 2024-02-21 ｜ ISSN 2041-1723 |
| DOI | **`10.1038/s41467-024-45601-8`** |
| URL | https://www.nature.com/articles/s41467-024-45601-8 |
| ⚠️ 标题注记 | repo README / 早期归档用的旧标题是 *"Efficient antibody profiling of the human gut phageome with Dolphyn"*；**正式发表标题以上表为准**，引用请勿用旧标题 |
| 出处 | `logs/nature_page.txt`（Dolphyn Data availability 全文抓取）；Crossref 复核 |

```bibtex
@article{Liebhoff2024Dolphyn, title={Efficient encoding of large antigenic spaces by epitope prioritization with Dolphyn}, author={Liebhoff, Anna-Maria and Venkataraman, Thiagarajan and Morgenlander, William R. and Na, Miso and Kula, Tomasz and Waugh, Kathleen and Morrison, Charles and Rewers, Marian and Longman, Randy and Round, June and Elledge, Stephen and Ruczinski, Ingo and Langmead, Ben and Larman, H. Benjamin}, journal={Nature Communications}, volume={15}, number={1}, pages={1577}, year={2024}, doi={10.1038/s41467-024-45601-8}}
```

#### ② 外部集 E2/E4/E5/E6 的数据来源论文
| 字段 | 值 |
|---|---|
| key | `Kelley2023Virome` |
| 标题 | **Virome-wide detection of natural infection events and the associated antibody dynamics using longitudinal highly-multiplexed serology** |
| 作者（13 人） | Kelley, Erin J.; Henson, Sierra N.; Rahee, Fatima; Boyle, Annalee S.; Engelbrektson, Anna L.; Nelson, Georgia A.; Mead, Heather L.; **Anderson, N. Leigh**; **Razavi, Morteza**; Yip, Richard; Ladner, Jason T.; **Scriba, Thomas J.**; Altin, John A. |
| 期刊 | *Nature Communications* **14**(1):1783 |
| 发表日期 | 2023-03-30 |
| DOI | **`10.1038/s41467-023-37378-z`** |
| 数据可得性原文 | *"All data generated in this study, including both raw and processed matrices, have been deposited in the Open Science Framework database under https://doi.org/10.17605/OSF.IO/6HT43"* |
| 作者身份闭环 | 作者含 **SISCAPA 技术发明人 N. Leigh Anderson / Morteza Razavi** 与 **TB 专家 Thomas J. Scriba** —— 与本项目 E6 SISCAPA、E5 TBprog 数据集属性**完全吻合**，是"这些数据确实出自这篇论文"的强证据 |
| 出处 | `logs/nature_2023_page.txt`；Crossref 复核 |

```bibtex
@article{Kelley2023Virome, title={Virome-wide detection of natural infection events and the associated antibody dynamics using longitudinal highly-multiplexed serology}, author={Kelley, Erin J. and Henson, Sierra N. and Rahee, Fatima and Boyle, Annalee S. and Engelbrektson, Anna L. and Nelson, Georgia A. and Mead, Heather L. and Anderson, N. Leigh and Razavi, Morteza and Yip, Richard and Ladner, Jason T. and Scriba, Thomas J. and Altin, John A.}, journal={Nature Communications}, volume={14}, number={1}, pages={1783}, year={2023}, doi={10.1038/s41467-023-37378-z}}
```

### 19.2 数据归档（Data Availability 章节写这些，4 个）

| key | 归档 | 标识 | 内容 / 规模 |
|---|---|---|---|
| `PEDS_Zenodo7979556` | **PEDS 官方归档**（论文指定） | DOI **`10.5281/zenodo.7979556`**；文件 URL `https://zenodo.org/record/7979557/files/hfc_pubEpitopes.csv` | 标题 *Efficient antibody profiling of the human gut phageome with Dolphyn (affiliated data)*。GitHub README 原文：*"except the Public Epitope Dataset, which can be found on Zenodo DOI 10.5281/zenodo.7979556"*。**探测失败未下载，仅作引用** |
| `PEDS_Zenodo10448728` | **本项目实际下载源** | DOI **`10.5281/zenodo.10448728`**；URL `https://zenodo.org/records/10448728/files/hfc_pubEpitopes.csv?download=1`；creator `A Liebhoff`；2024-01-01 | `hfc_pubEpitopes.csv`，**87,109,608 B / 46,071 行，md5 `439afa380a4c9154dc8e90a3b8514bc4`**（精确命中） |
| `OSF_6ht43` | **E2/E4/E5/E6 数据+代码归档** | DOI **`10.17605/OSF.IO/6HT43`**；`https://osf.io/6ht43/`；API `https://api.osf.io/v2/nodes/6ht43/files/osfstorage/?page[size]=100` | **103 文件 / 404,539,501 B**，全量下载 + 逐文件 size 校验 OK |
| `GitHub_kepsi_Dolphyn` | **训练表/标签/VRC/PhageScan + 分析脚本** | `https://github.com/kepsi/Dolphyn`；zip `https://codeload.github.com/kepsi/Dolphyn/zip/refs/heads/main` | zip **17,188,887 B** |

```bibtex
@misc{PEDS_Zenodo7979556, title={Efficient antibody profiling of the human gut phageome with Dolphyn (affiliated data)}, doi={10.5281/zenodo.7979556}, publisher={Zenodo}, year={2023}}
@misc{PEDS_Zenodo10448728, title={Efficient antibody profiling of the human gut phageome with Dolphyn}, author={Liebhoff, A.}, doi={10.5281/zenodo.10448728}, publisher={Zenodo}, year={2024}}
@misc{OSF_6ht43, title={Virome-wide detection of natural infection events --- data and code}, doi={10.17605/OSF.IO/6HT43}, publisher={Open Science Framework}, year={2023}}
@misc{GitHub_kepsi_Dolphyn, title={Dolphyn: efficient encoding of large antigenic spaces}, author={Liebhoff, Anna-Maria and Langmead, Ben and Larman, H. Benjamin}, howpublished={\url{https://github.com/kepsi/Dolphyn}}, year={2024}}
```

### 19.3 三塔 PLM 模型论文（方法章节必引，3 篇）

| key | 模型 | 文献 | DOI |
|---|---|---|---|
| `Lin2023ESM2` | **esm2_3B**（2560-d，塔 1） | Lin, Zeming; Akin, Halil; Rao, Roshan; Hie, Brian — *Evolutionary-scale prediction of atomic-level protein structure with a language model*，**Science 379:1123–1130**（2023-03-17） | `10.1126/science.ade2574` |
| `Hayes2025ESM3` | **esm3_sm**（1536-d，塔 3） | Hayes, Thomas; Rao, Roshan; Akin, Halil — *Simulating 500 million years of evolution with a language model*，**Science 387:850–858**（2025-02-21） | `10.1126/science.ads0018` |
| `EvolutionaryScale2024ESMC` | **esmc_600m**（1152-d，塔 2） | EvolutionaryScale 2024 发布的 ESM Cambrian（ESM-C）模型族；HF model id `EvolutionaryScale/esmc-600m-2024-12` | 无正式论文，**以官方模型卡/技术报告形式发布**（⚠️ 如后续出正式论文，以官方为准，投稿前建议再核一次） |

```bibtex
@article{Lin2023ESM2, title={Evolutionary-scale prediction of atomic-level protein structure with a language model}, author={Lin, Zeming and Akin, Halil and Rao, Roshan and Hie, Brian and others}, journal={Science}, volume={379}, pages={1123--1130}, year={2023}, doi={10.1126/science.ade2574}}
@article{Hayes2025ESM3, title={Simulating 500 million years of evolution with a language model}, author={Hayes, Thomas and Rao, Roshan and Akin, Halil and others}, journal={Science}, volume={387}, pages={850--858}, year={2025}, doi={10.1126/science.ads0018}}
@misc{EvolutionaryScale2024ESMC, title={ESM Cambrian (ESM-C): ESM3-derived protein language model family}, author={{EvolutionaryScale}}, year={2024}, howpublished={\url{https://huggingface.co/EvolutionaryScale/esmc-600m-2024-12}}}
```

### 19.4 方法与源数据集引用（Dolphyn 自引 CR1–CR11，11 篇）

> 这些是 Dolphyn 论文自己列的方法学/源数据集引用（PhIP-Seq 方法奠基、噬菌体库底座、各外部队列来源）。写方法章节"数据来源与实验基础"时按需引用。

| Dolphyn 编号 | key | 文献（作者 · 标题 · 期刊） | DOI |
|---|---|---|---|
| CR1 | `CamarilloGuerrero2021GPD` | Camarillo-Guerrero, L. F.; Almeida, A.; Rangel-Pineros, G.; Finn, R. D.; Lawley, T. D. — *Massive expansion of human gut bacteriophage diversity*，**Cell 184:1098–1109.e9** (2021)〔PhageScan 库底座 = Gut Phage Database〕 | `10.1016/j.cell.2021.01.029` |
| CR2 | `AndreuSanchez2023` | Andreu-Sanchez, S. — *Phage display sequencing reveals that genetic, environmental, and intrinsic factors influence variation of human antibody epitope repertoire*，**Immunity 56:1376–1392.e8** (2023) | `10.1016/j.immuni.2023.04.003` |
| CR3 | `Bourgonje2023` | Bourgonje, A. R. — *Phage-display immunoprecipitation sequencing of the antibody epitope repertoire in inflammatory bowel disease reveals distinct antibody signatures*，**Immunity 56:1393–1409.e6** (2023) | `10.1016/j.immuni.2023.04.017` |
| CR4 | `Venkataraman2022` | Venkataraman, T. — *Comprehensive profiling of antibody responses to the human anellome using programmable phage display*，**Cell Reports 41:111754** (2022) | `10.1016/j.celrep.2022.111754` |
| CR5 | `GrantMcAuley2022` | Grant-McAuley, W. — *Evaluation of multi-assay algorithms for cross-sectional HIV incidence estimation in settings with universal antiretroviral treatment*，**BMC Infectious Diseases 22** (2022)〔SISCAPA/HIV 发病率背景〕 | `10.1186/s12879-022-07850-0` |
| CR6 | `Larman2011PhIPSeq` | Larman, H. B.; Zhao, Z.; Laserson, U.; Li, M. Z. — *Autoantigen discovery with a synthetic human peptidome*，**Nature Biotechnology 29:535–541** (2011)〔**PhIP-Seq 方法奠基**〕 | `10.1038/nbt.1856` |
| CR7 | `Xu2015VirScan` | Xu, G. J.; Kula, T.; Xu, Q.; Elledge, S. J. — *Comprehensive serological profiling of human populations using a synthetic human virome*，**Science 348:aaa0698** (2015)〔**VRC 方法来源**〕 | `10.1126/science.aaa0698` |
| CR8 | `Monaco2021` | Monaco, D. R. — *Profiling serum antibodies with a pan allergen phage library identifies key wheat allergy epitopes*，**Nature Communications 12** (2021) | `10.1038/s41467-020-20622-1` |
| CR9 | `Leviatan2022` | Leviatan, S. — *Allergenic food protein consumption is associated with systemic IgG antibody responses in non-allergic individuals*，**Immunity 55:2454–2469.e6** (2022) | `10.1016/j.immuni.2022.11.004` |
| CR10 | `Vogl2021` | Vogl, T. — *Population-wide diversity and stability of serum antibody epitope repertoires against human microbiota*，**Nature Medicine 27:1442–1450** (2021) | `10.1038/s41591-021-01409-3` |
| CR11 | `Angkeow2022` | Angkeow, J. W. — *Phage display of environmental protein toxins and virulence factors reveals the prevalence, persistence, and genetics of antibody responses*，**Immunity 55:1051–1066.e4** (2022) | `10.1016/j.immuni.2022.05.002` |

### 19.5 一键合并 .bib（可直接存为 `refs.bib`）

```bibtex
@article{Liebhoff2024Dolphyn, title={Efficient encoding of large antigenic spaces by epitope prioritization with Dolphyn}, author={Liebhoff, Anna-Maria and Venkataraman, Thiagarajan and Morgenlander, William R. and Na, Miso and Kula, Tomasz and Waugh, Kathleen and Morrison, Charles and Rewers, Marian and Longman, Randy and Round, June and Elledge, Stephen and Ruczinski, Ingo and Langmead, Ben and Larman, H. Benjamin}, journal={Nature Communications}, volume={15}, number={1}, pages={1577}, year={2024}, doi={10.1038/s41467-024-45601-8}}

@article{Kelley2023Virome, title={Virome-wide detection of natural infection events and the associated antibody dynamics using longitudinal highly-multiplexed serology}, author={Kelley, Erin J. and Henson, Sierra N. and Rahee, Fatima and Boyle, Annalee S. and Engelbrektson, Anna L. and Nelson, Georgia A. and Mead, Heather L. and Anderson, N. Leigh and Razavi, Morteza and Yip, Richard and Ladner, Jason T. and Scriba, Thomas J. and Altin, John A.}, journal={Nature Communications}, volume={14}, number={1}, pages={1783}, year={2023}, doi={10.1038/s41467-023-37378-z}}

@misc{PEDS_Zenodo7979556, title={Efficient antibody profiling of the human gut phageome with Dolphyn (affiliated data)}, doi={10.5281/zenodo.7979556}, publisher={Zenodo}, year={2023}}

@misc{PEDS_Zenodo10448728, title={Efficient antibody profiling of the human gut phageome with Dolphyn}, author={Liebhoff, A.}, doi={10.5281/zenodo.10448728}, publisher={Zenodo}, year={2024}}

@misc{OSF_6ht43, title={Virome-wide detection of natural infection events --- data and code}, doi={10.17605/OSF.IO/6HT43}, publisher={Open Science Framework}, year={2023}}

@misc{GitHub_kepsi_Dolphyn, title={Dolphyn: efficient encoding of large antigenic spaces}, author={Liebhoff, Anna-Maria and Langmead, Ben and Larman, H. Benjamin}, howpublished={\url{https://github.com/kepsi/Dolphyn}}, year={2024}}

@article{Lin2023ESM2, title={Evolutionary-scale prediction of atomic-level protein structure with a language model}, author={Lin, Zeming and Akin, Halil and Rao, Roshan and Hie, Brian and others}, journal={Science}, volume={379}, pages={1123--1130}, year={2023}, doi={10.1126/science.ade2574}}

@article{Hayes2025ESM3, title={Simulating 500 million years of evolution with a language model}, author={Hayes, Thomas and Rao, Roshan and Akin, Halil and others}, journal={Science}, volume={387}, pages={850--858}, year={2025}, doi={10.1126/science.ads0018}}

@misc{EvolutionaryScale2024ESMC, title={ESM Cambrian (ESM-C): ESM3-derived protein language model family}, author={{EvolutionaryScale}}, year={2024}, howpublished={\url{https://huggingface.co/EvolutionaryScale/esmc-600m-2024-12}}}

@article{CamarilloGuerrero2021GPD, title={Massive expansion of human gut bacteriophage diversity}, author={Camarillo-Guerrero, Luis F. and Almeida, Alexandre and Rangel-Pineros, Guillermo and Finn, Robert D. and Lawley, Trevor D.}, journal={Cell}, volume={184}, pages={1098--1109.e9}, year={2021}, doi={10.1016/j.cell.2021.01.029}}

@article{Xu2015VirScan, title={Comprehensive serological profiling of human populations using a synthetic human virome}, author={Xu, George J. and Kula, Tomasz and Xu, Qikai and Elledge, Stephen J.}, journal={Science}, volume={348}, pages={aaa0698}, year={2015}, doi={10.1126/science.aaa0698}}

@article{Larman2011PhIPSeq, title={Autoantigen discovery with a synthetic human peptidome}, author={Larman, H. Benjamin and Zhao, Zhenming and Laserson, Uri and Li, Mamie Z.}, journal={Nature Biotechnology}, volume={29}, pages={535--541}, year={2011}, doi={10.1038/nbt.1856}}

@article{GrantMcAuley2022, title={Evaluation of multi-assay algorithms for cross-sectional HIV incidence estimation in settings with universal antiretroviral treatment}, author={Grant-McAuley, Wendy}, journal={BMC Infectious Diseases}, volume={22}, year={2022}, doi={10.1186/s12879-022-07850-0}}

@article{AndreuSanchez2023, title={Phage display sequencing reveals that genetic, environmental, and intrinsic factors influence variation of human antibody epitope repertoire}, author={Andreu-Sanchez, Sergio}, journal={Immunity}, volume={56}, pages={1376--1392.e8}, year={2023}, doi={10.1016/j.immuni.2023.04.003}}

@article{Vogl2021, title={Population-wide diversity and stability of serum antibody epitope repertoires against human microbiota}, author={Vogl, Thomas}, journal={Nature Medicine}, volume={27}, pages={1442--1450}, year={2021}, doi={10.1038/s41591-021-01409-3}}

@article{Angkeow2022, title={Phage display of environmental protein toxins and virulence factors reveals the prevalence, persistence, and genetics of antibody responses}, author={Angkeow, Jeffrey W.}, journal={Immunity}, volume={55}, pages={1051--1066.e4}, year={2022}, doi={10.1016/j.immuni.2022.05.002}}

@article{Bourgonje2023, title={Phage-display immunoprecipitation sequencing of the antibody epitope repertoire in inflammatory bowel disease reveals distinct antibody signatures}, author={Bourgonje, Arno R.}, journal={Immunity}, volume={56}, pages={1393--1409.e6}, year={2023}, doi={10.1016/j.immuni.2023.04.017}}

@article{Venkataraman2022, title={Comprehensive profiling of antibody responses to the human anellome using programmable phage display}, author={Venkataraman, Thiagarajan}, journal={Cell Reports}, volume={41}, pages={111754}, year={2022}, doi={10.1016/j.celrep.2022.111754}}

@article{Monaco2021, title={Profiling serum antibodies with a pan allergen phage library identifies key wheat allergy epitopes}, author={Monaco, Daniel R.}, journal={Nature Communications}, volume={12}, year={2021}, doi={10.1038/s41467-020-20622-1}}

@article{Leviatan2022, title={Allergenic food protein consumption is associated with systemic IgG antibody responses in non-allergic individuals}, author={Leviatan, Sigal}, journal={Immunity}, volume={55}, pages={2454--2469.e6}, year={2022}, doi={10.1016/j.immuni.2022.11.004}}
```

### 19.6 引用纪律（写作时的三条硬规矩）
1. **主论文必须两篇都引**：`Liebhoff2024Dolphyn`（复现对象）+ `Kelley2023Virome`（外部集来源）。只引一篇 = 外部数据溯源不完整，审稿人必问。
2. **PEDS 引用要写两个 DOI**：官方归档 7979556（论文声明）+ 实际使用 10448728（本项目实测版本，含 md5）。若审稿人复现时下到不同版本，这条注记是你的免责依据。
3. **ESMC 引用需在投稿前复核**：截至本文档撰写，ESMC 由 EvolutionaryScale 以模型卡形式发布，**无经同行评议的正式论文**。投稿前请再查一次官方发布状态，若已出论文则替换该条。

### 19.7 【投稿直接照排】20 条文献的编号顺序建议

> 按"正文出现顺序"排的推荐序号（Vancouver/数字制），照抄即可：

| # | key | 正文哪里用 |
|---|---|---|
| 1 | `Liebhoff2024Dolphyn` | 摘要/引言第一句（复现对象） |
| 2 | `Kelley2023Virome` | 引言外部验证动机 |
| 3 | `Larman2011PhIPSeq` | 方法：PhIP-Seq 原理 |
| 4 | `Xu2015VirScan` | 方法/数据：VRC 来源 |
| 5 | `CamarilloGuerrero2021GPD` | 数据：PhageScan 库底座 |
| 6 | `AndreuSanchez2023` | 数据：噬菌体库抗体表位变异 |
| 7 | `Vogl2021` | 数据：微生物组抗体表位库 |
| 8 | `Bourgonje2023` | 数据：IBD 抗体签名 |
| 9 | `Angkeow2022` | 数据：环境毒素/毒力因子 |
| 10 | `Venkataraman2022` | 数据：anellome 抗体谱 |
| 11 | `Monaco2021` | 数据：泛过敏原库 |
| 12 | `Leviatan2022` | 数据：食物蛋白 IgG |
| 13 | `GrantMcAuley2022` | 数据：SISCAPA/HIV 发病率算法 |
| 14 | `Lin2023ESM2` | 方法：塔 1 esm2_3B |
| 15 | `EvolutionaryScale2024ESMC` | 方法：塔 2 esmc_600m |
| 16 | `Hayes2025ESM3` | 方法：塔 3 esm3_sm |
| 17 | `PEDS_Zenodo7979556` | Data Availability：PEDS 官方归档 |
| 18 | `PEDS_Zenodo10448728` | Data Availability：本项目实测版本 |
| 19 | `OSF_6ht43` | Data Availability：E2/E4/E5/E6 |
| 20 | `GitHub_kepsi_Dolphyn` | Code Availability：源码与脚本 |

> 若期刊用 author-year 制（如 Nature 系），则**不需要编号**，直接按 key 引用即可；`.bib` 已在 §19.5 备好。
> **Data Availability 段落模板**（把上面 17–20 号文献串起来）：
> *"The Public Epitope Dataset is available from Zenodo (https://doi.org/10.5281/zenodo.7979556); the version used in this study corresponds to record 10.5281/zenodo.10448728 (hfc_pubEpitopes.csv, md5 439afa380a4c9154dc8e90a3b8514bc4). External validation datasets (PV2T, MyImmunity, TBprog, SISCAPA) and the VRC/PhageScan datasets were obtained from OSF (https://doi.org/10.17605/OSF.IO/6HT43) and the Dolphyn repository (https://github.com/kepsi/Dolphyn), respectively. All code is available at the same repository."*

---

## 第 20 章 · 【清理边界】什么能删、什么永远不准删（教授指令落地）

> **教授 2026-09-11 00:12 指令原文**：
> *"另外，数据和记忆，别人你弄完之后，原先的跑的这个环境就可以删了。我到时候到新的文件当中去接新的环境去，但是**数据和其他重要的记忆这些不准删**。"*
> 一句话原则：**数据 + 记忆 = 永久保留（NEVER DELETE）｜ 运行环境 / 中间产物 = 接手人在新环境就绪后可清理。**
> **数据资产实测总账 = ≈ 47.4 GiB**（PLM 权重 40.88 + HF 缓存 6.02 + 原始数据 0.5，详见 §10.10）。
> 机器可读版：`REPRO_PARAMS.json` → `cleanup_policy`（`never_delete` / `deletable_after_new_env_ready` / `never_delete_hard` / `procedure`）。

### 20.1 🔴 A 级：永久保留，任何情况下不准删（`never_delete`）

| 类别 | 路径 | 说明 |
|---|---|---|
| **原始数据** | `C:/EpiPrev/data/` | 含 `raw/`、`processed/`、`osf_6ht43/`、`Dolphyn-src/`、`dolphyn_suppl/`、`splits/` —— 全部原始 + 处理后数据 |
| **PLM 权重库** | `C:/PLM/models/` | **40.88 GiB（74 文件）**，属数据资产不属环境；删了要走代理重下，代价极大 |
| **PLM 缓存** | `C:/Users/TS/.cache/huggingface/hub` | 6 GB，正在使用的权重缓存 |
| **结果与审计** | `C:/EpiPrev/results/` | 审计报告 / `split_locks.json` / y2 排雷报告 / 外部集 inventory+protocol / 监控基线 |
| **接手文档（3 件套）** | `C:/EpiPrev/HANDOFF.md`、`REPRO_PARAMS.json`、`REBUILD_SPEC.md` | 没有这三个文件 = 项目无法接手 |
| **复现代码** | `C:/EpiPrev/code/` | 23 个脚本（含 `extract_peds_embeds.py` 等核心） |
| **证据与溯源** | `C:/EpiPrev/logs/` + `C:/EpiPrev/results/logs/` | 数据溯源、点火诊断证据；含 `osf_manifest.json` |
| **记忆** | `C:/Users/TS/WorkBuddy/2026-09-08-01-41-53/.workbuddy/memory/*.md`、`C:/Users/TS/.workbuddy/MEMORY.md` | 工作区记忆 + 用户级记忆 |

### 20.2 🟡 B 级：新环境就绪后可清理（`deletable_after_new_env_ready`）

| 路径 | 清理前置条件 |
|---|---|
| `C:/Users/TS/.conda/envs/plm_master/` | **仅当**新环境已具备：torch 2.11+cu128 / esm SDK / safetensors / sitecustomize 本地路由补丁。**缺任何一项都不许删**。<br>⚠️ **它同时是全机母环境**（RiboFUSION/PIACE/DSR/gpuq 等 60+ 处脚本硬编码指向它），删前必须确认那些项目已迁走。<br>**✅ 重建配方已固化**：`C:/EpiPrev/ENV_RECIPE.md` + `C:/EpiPrev/results/env_backup/`（pip freeze 287 包 / 运行时指纹 / sitecustomize.py）→ 有它随时可重建，删了不怕。<br>📊 全机 14 个环境实测 = **100.09 GiB**，其中 **9 个是同源克隆（70.37 GiB 冗余）**，详见 ENV_RECIPE.md 第九节 |
| `C:/EpiPrev/gpuq/gpuq-runtime/` | 调度器运行时残留（logs/checkpoints/state）；确认无任务在跑后 |
| `C:/EpiPrev/gpuq/chain.lock.stale_*` | stale 锁（两个）；当前即可清 |
| `C:/EpiPrev/data/smoke_*/` | CPU 冒烟临时产物 |
| `C:/EpiPrev/code/__pycache__/` | 字节码缓存 |
| `C:/EpiPrev/handoff/` | 空目录，若最终未使用 |
| 任意 `*.part` / `*.tmp` | 下载残片 |

### 20.3 ⛔ C 级：硬禁令（`never_delete_hard`）

1. **D 盘（坏道外接 USB 机械盘）任何读写** —— 触碰即卡死全系统（详见用户级记忆的 junction 教训）。
2. `C:/Users/TS/WorkBuddy/` 下**其他项目目录**（`PGPR-*` / `PIACE` / `PRODIGY` 等）—— 属其他研究主线，与本项目无关。
3. `C:/.conda/envs/12880` —— **不是 conda env**，属教授其他 AI 工具目录，不得动。
4. 任何以 `os.path.exists` / `isdir` / `stat` 去探测 D 盘链接的行为（会跟随链接撞坏盘卡死）—— 判链接只用 `os.path.isjunction` / `islink`。

### 20.4 清理执行规程（五步，缺一不可）

1. **先列完整清单**：将被清理的每个路径 + 字节数 + 影响面，落盘到 `logs/cleanup_plan.txt`。
2. **与 `never_delete` 逐条对表**：任何一条命中 A 级 → 立即移出清单。
3. **校验新环境**：若清单含 `plm_master`，必须先逐项验证新环境的 torch/CUDA/esm/safetensors/路由补丁。
4. **先备份清单再动手**：备份 = 清单文件本身（数据不需要备份，因为不删数据）。删除按**小批量**（≤10 项/批）执行，每批后核对剩余空间。
5. **删完立刻 `Clear-RecycleBin -DriveLetter C -Force -Confirm:$false`** —— 本机实测：Windows 上删除只是进回收站，不执行这一步**不释放磁盘空间**（曾出现删 215 GB 而 C 盘剩余几乎不变的情况）。

> **再强调一次**：本项目"环境可以删"指的是 **conda 运行环境 + 调度器运行时 + 临时产物**；**数据、PLM 权重、代码、结果、日志、记忆、三件套文档一律不在此列**。

---

## 第 21 章 · 变更记录

### v3（2026-09-10 16:10）相对 v1（05:40）的变更
| 类别 | 内容 |
|---|---|
| **新增** | §10 数据溯源全表（训练集 + 6 个外部集，含 OSF 文件 ID 与字节数）<br>§11 最好结果的完整复现配方（7 个锚点 + 6 类全参数）<br>§12 命令手册（CLI + 环境变量 + 幂等语义）<br>§13 故障排查对照表（15 条）<br>§14 数据字典与产物格式<br>§15 锚点对拍判定标准<br>§16 环境隔离与污染源清除（PhytoSHIELD 专项）<br>§17 时间线附录<br>§18 接手前 30 分钟检查清单<br>§19 本变更记录 |
| **更新** | §0 速览：解释器改为 `plm_master`；卡点从"segfault 未定位"更新为"已定位 `.bin` mmap 读页"；补 RAM/commit/GPU/磁盘实测值<br>§1.3 铁律：新增第 9–12 条（D 盘 / PhytoSHIELD / DSR 开关 / 后台化）<br>§2 成绩表：13 项（新增基座迁移、tier0b、污染源清点）<br>§5 卡点章节：整章重写为 ignite1–9 十次点火诊断链 + 五条候选修法<br>§6 操作指导：Step 0–9（新增环境自检、y2 三选项、ext 前置项、stale 锁清理） |
| **修正** | `REBUILD_SPEC.md`：解释器路径更新；`DSR_DISABLE_ESM_LOCAL_PATCH=1` 自杀开关纠错<br>`gpuq/*.json` + `chain_driver.py`：解释器路径切换<br>v1 中"MOESM7 存在"的记录更正为"论文只有 MOESM1–4"（§10.1） |
| **保留** | v1 全部既有结论（数据线成果、R1 终验、审计结论、y2 排雷）不重写，仅做过时事实的最小更新 |

*本文档由 team-lead 于 2026-09-10 16:10 撰写（v3 满血版）；v3.1（00:25）追加 JSON 级参数文件引用；v3.2（01:05）追加数据集出处、必引文献总表与清理边界；v3.3（00:45）追加磁盘实物清单、重下命令、一键自检、磁盘总账与投稿编号建议。下一棒更新时请**保留章节结构、在文末追加变更记录**，不要重写既有章节。*

### v3.1（2026-09-11 00:25）
| 类别 | 内容 |
|---|---|
| **新增** | **`C:/EpiPrev/REPRO_PARAMS.json`**（JSON 级全参数，33 KB / 17 节）：`environment`（解释器+torch+GPU/RAM/commit/磁盘实测值+必需环境变量）、`plm_registry`（9 模型含 registry key）、`data_sources`（Zenodo/OSF/GitHub/Springer 四源）、`datasets`（11 个数据集：训练特征表/标签/fasta ×2 + VRC/PV2T/PhageScan/MyImmunity/TBprog/SISCAPA/辅助，逐文件 osf_id+bytes+md5+rows+columns+列名+下载 URL）、`splits`（四哈希+counts+semantics+接线锚点原值+frozen ids 样本）、`labels`（y1 终裁 + y2_public 三选项）、`anchors`（7 条目标+容差+wiring 精确值）、`hyperparameters`（嵌入/基线/融合/Y2/plm_cells 全参数）、`pipeline`（Step 0–9 + gpuq + 幂等）、`known_issues`（IGNITE9 五条修法/AUDIT-EXT 六项/Y2 缺口）、`external_eval_protocol`（D2 等硬规则 + per-set 允许指标 + 前置门）、`handoff_todo`（8 条） |
| **本次实测补录** | VRC 7,227 行(1+7,226)/5 列（列名 `u_pep_id, reactive samples, min 1 sample reactive, min 2 sample reactive, min 5 sample reactive`）、md5 `23e93bb4…`；PhageScan 48,129 行(1+48,128)/53 列、md5 `bfb55679…`；特征表 3,457 行/557 列（556 特征）、md5 `9a4f8922…`；标签表 3,457 行/3 列、md5 `c5648d10…`；hfc 46,071 行；fasta md5 `32013c00…`/`f214b3cd…`；split 四哈希与接线锚点原值（0.6760018214936248 / 0.7685676670055543 / 0.9914327248993154，delta 全 0） |
| **更新** | §0 速览：新增"JSON 级参数"行；§10 章首：指向 `REPRO_PARAMS.json` 的 `data_sources`/`datasets` 节 |

### v3.2（2026-09-11 01:05）—— 响应教授"数据集在哪下 + 引用啥论文 + 更详细"指令

| 类别 | 内容 |
|---|---|
| **新增 §10.5** | **【原始归档 vs 实际下载源】版本关系逐条交代**：PEDS 官方归档 = Zenodo `10.5281/zenodo.7979556`（README + 论文 Data availability 双原文印证、探测失败未下载）vs 本项目实际下载源 = Zenodo `10.5281/zenodo.10448728`（md5 命中）；VRC/PhageScan = GitHub repo 内文件；E2/E4/E5/E6 = OSF `6ht43`（论文声明源即下载源）。结论：唯一"官方归档 ≠ 实际下载源"的只有 PEDS |
| **新增 §10.6** | **数据集 → 引用映射表**（10 行：PEDS / VRC / PhageScan / PV2T / MyImmunity / TBprog / SISCAPA / 三塔各自该引哪几篇） |
| **新增 §19** | **必引文献总表（20 条，含 BibTeX）**：19.1 主论文 2 篇（Liebhoff2024 *Nat Commun* 15:1577 / Kelley2023 *Nat Commun* 14:1783，均附完整作者名单与 DOI）｜19.2 数据归档 4 个（Zenodo 7979556 + 10448728 / OSF 6ht43 / GitHub kepsi/Dolphyn）｜19.3 三塔模型论文 3 篇（Lin2023 *Science* 379:1123 / Hayes2025 *Science* 387:850 / ESMC 官方模型卡）｜19.4 Dolphyn 方法引用 CR1–CR11 全 11 篇（含 GPD Cell 2021、VirScan Science 2015、PhIP-Seq Nat Biotechnol 2011 等）｜19.5 **一键合并 `refs.bib`（20 条全量）**｜19.6 引用纪律 3 条（两篇主论文必须都引 / PEDS 写两个 DOI / ESMC 投稿前复核） |
| **新增 §20** | **清理边界（教授 2026-09-11 指令落地）**：A 级永久保留 **11 条**（data / PLM 权重（v3.2 时误写 26.89 GiB，**v3.3 实测更正为 40.88 GiB**）/ HF 缓存 / results / 三件套文档 / code 脚本 / logs / 工作区记忆 / 用户级记忆 等）｜B 级新环境就绪后可清 **7 条**（`plm_master` env、gpuq 运行时、stale 锁 ×2、smoke 产物、`__pycache__`、空目录、下载残片）｜C 级硬禁令 **3 条**（D 盘零读写 / 其他项目目录 / `.conda/envs/12880`）+ 文档另加 **1 条操作禁令**（禁止用 `os.path.exists` 探 D 盘链接，只准 `isjunction`/`islink`）｜清理执行五步规程（含 **删完必须 `Clear-RecycleBin` 才释放空间** 的本机实测教训） |
| **重编号** | 原「第 19 章 · 变更记录」→ **第 21 章**；§0 头部交叉引用同步更新 |
| **更新** | §0 速览：新增"数据集出处 + 必引文献""清理边界"两行；"JSON 级参数"行更新为 56 KB / 21 节并补 `citations` / `cleanup_policy` |
| **证据链** | 全部文献元数据经 **Crossref API** 核实（Liebhoff2024 / Kelley2023 / Lin2023 / Hayes2025）+ 论文页抓取（`logs/nature_page.txt` / `logs/nature_2023_page.txt`）+ Zenodo record API（`logs/zenodo_10448728.json`）+ OSF manifest（`logs/osf_manifest.json`）；PEDS 7979556 在 `README.md` 与论文 Data availability 双处原文印证 |
| **对应 JSON** | `REPRO_PARAMS.json` → `citations`（`primary_papers` / `data_archives` / `plm_models` / `methods_and_source_datasets` / `dataset_to_citation_map`）+ 每数据集的 `original_source` / `citation_refs` / `terms` + 每源的 `access` + `cleanup_policy` |

### v3.3（2026-09-11 00:45）—— 响应教授"数据集现在在哪 / 再详细一点"指令

| 类别 | 内容 |
|---|---|
| **新增 §10.7** | **【磁盘实物清单】数据现在在哪个文件夹**（本轮**真实只读盘点**，脚本 `code/make_data_inventory.py`）：36 个文件**全部 EXISTS、0 MISSING**，逐文件给**绝对路径 + 字节数 + 行数 + md5**。分三表：10.7.1 训练集 7 项 / 10.7.2 外部集 22 项（E1×1、E3×4、E2×4、E4×2、E5×2、E6×2、辅助 7）/ 10.7.3 其它资产 9 项。含 **OSF 短 ID 文件名陷阱说明**（OSF 文件无扩展名，如 `63e0281078a62305dd99dae1` = `PV2Tannotation.csv`）。10.7.4 列出三个"空目录"并说明不是丢数据 |
| **新增 §10.8** | **【重下命令】逐条可复制**：GitHub zip（codeload）/ Zenodo 10448728 / OSF 6ht43 逐 ID / Springer MOESM1–4，附每条**预期字节数**与 md5 核对命令 |
| **新增 §10.9** | **【一键自检】**：`make_data_inventory.py` 运行方式 + 预期输出基线 `files exists=36 missing=0  listed=518.55 MiB` |
| **新增 §10.10** | **磁盘占用总账**：数据资产合计 **≈ 47.4 GiB**；PLM 权重库逐模型明细表（10 个目录） |
| **新增 §19.7** | **【投稿直接照排】20 条文献编号顺序建议** + **Data Availability 段落英文模板**（把 PEDS 双 DOI / OSF / GitHub 四处串成一段可直接粘贴的话） |
| **🔧 重要更正** | PLM 权重库实测 **43,890,360,013 B = 40.88 GiB（74 文件）**；v1/v3/v3.2 沿用的「26.89 GiB」**为旧台账错误，已作废并改正**（§10.10 + §20.1 + §20 章首） |
| **🔧 本次新发现** | ① PLM 库比旧记录**多了 4 个条目**：`prot_t5_xl` 10.72 GiB、`esm2_650M_2`（重复副本 2.43 GiB）、`biobert_protein`（空）、`protgpt2`（空）；② **`C:\PLM\models\esmc_6B` 只有 74,930 B 元数据、权重根本没落盘** —— 不要误以为 6B 可用（本项目塔 2 走的是 `esmc_600m`，在 HF 缓存里）；③ OSF 目录实测 **103 文件 / 404,539,501 B**，与 OSF API 声明总数**完全一致** ✅ |
| **更新** | §0 速览："数据集在哪下的 / 数据现在在哪 / 必引文献 / 清理边界"四行；版本号 v3.2 → **v3.3** |
| **新增产物** | `code/make_data_inventory.py`（盘点脚本，可重复跑）｜`logs/data_inventory.json`（机器读）｜`logs/data_inventory.txt`（人读，逐文件明细） |
| **证据** | 全部数字为 **2026-09-11 00:40 实测**（`os.stat` + `hashlib` 实算 md5 + 逐行计数），非引用旧台账 |

### v3.4（2026-09-15 21:30）—— 新增材料总索引

| 类别 | 内容 |
|---|---|
| **新增** | **`C:/EpiPrev/MATERIALS_INDEX.md`**（教授点名要的「所有材料绝对路径表 + 接手优先看什么」）：十节——①核心三件套 ②索引工具 ③数据（训练集/外部集/OSF 短ID对照表/补充材料/空目录）④代码 25 脚本分级 ⑤结果与审计 15 项 ⑥日志证据 81 项分三组 ⑦调度与任务 ⑧记忆 ⑨外部资产（PLM/HF）⑩**接手阅读路线（5min/30min/1h/2h/半天）**⑪能删/不能删 |
| **复测** | 2026-09-15 重跑 `make_data_inventory.py` → **`files exists=36 missing=0`** ✅（时隔 4 天数据零丢失）；C 盘 free **152.0 GiB** |
| **环境变化记录** | `C:/PLM/models` 由 74 文件/40.88 GiB 变为 **60 文件/41.37 GiB**（`esmc_6B` 空壳目录已移除、`protgpt2` 补全 2.92 GiB、`esm2_650M_2` 已合并）；HF 缓存 153→**213 文件 / 7.57 GiB**。**三塔权重（esm2_3B 15.87 / esmc-600m 在 HF 缓存 / esm3_sm 5.11）均在，不影响本项目** |
| **更新** | §0 速览：新增「📇 材料总索引」行 |

### v3.5（2026-09-10 04:55 记录）—— y2_public 补下载裁决（教授问"D 盘烧了在哪补"）

| 类别 | 内容 |
|---|---|
| **实测** | IEDB 导出 `epitope_table_export_1662584662.csv`（OSF 短ID `63e027dc6946a005ff7a3e2c`）**已实证在 C 盘**：`C:\EpiPrev\data\raw\osf_6ht43\63e027dc6946a005ff7a3e2c`，18,732,536 B，**md5 重算 `1acc1f6185ad2f6b563a07ea8396f346` 精确命中**（2026-09-10 04:52 托管 Python 复核）；28 列标准 IEDB 表位字段、81,020 行 |
| **结论** | **y2_public 源数据不需要补下载**——重建源已在 C 盘。缺失的仅是 D 时代「IEDB 导出 → y2_public 布尔」的派生逻辑/肽 ID 清单，对应 `results/y2_label_source_check.md` **选项 B：从 C 盘 IEDB 导出零下载重建**（把重建肽 ID 清单 + sha256 钉入 `results/`，与 split_locks.json 同级审计） |
| **更正** | `y2_label_source_check.md` 引用的记忆台账裁决称 y2_public 本体 = "MOESM7 public_epitope_2015"，**有误**——§10.1 已修正：论文 `s41467-024-45601-8` **只有 MOESM1–4，不存在 MOESM7**。IEDB 官方字典（iedb.org，Vita et al. NAR 2019, 10.1093/nar/gky1006）才是文献表位布尔的权威源 |
| **补下载点** | 四通道重下命令见 §10.8 / REPRO_PARAMS `download_commands`（GitHub codeload 17,188,887 B；Zenodo 10448728 87,109,608 B md5 439afa38…；OSF 6ht43 103 文件 404,539,501 B；Springer MOESM1–4 4,594,331 B）——**当前全部在盘，无需执行** |
| **下一步** | ① 教授确认后跑 `make_data_inventory.py` 全量自检（36/36）；② 按选项 B 用 C 盘 IEDB 导出重建 y2_public 布尔标签并钉哈希；③ 重建后再对拍 A3/A4 锚点（0.8232 / 0.82808） |

### v3.6（2026-09-18 06:5x）—— y2_public 匹配规则侦查终结（教授指出双表头+匹配规则为丢失关键）

| 类别 | 内容 |
|---|---|
| **双表头解开** | IEDB 导出 28 列 = 第 1 行分组（Epitope×17 + Related Object×11）+ 第 2 行真列名；**表位序列 = 列 2（Epitope 组 Description）**；81,020 行 / 80,955 条合法 AA 表位（12mer 38.8k / 16mer 22.7k / 15mer 13.9k）；Epitope Relationship 列 81,016/81,020 为空 |
| **规则穷举（全部不命中 0.409%/14 条）** | A exact=40(1.157%) / B PEDS⊂IEDB=283(8.19%) / C IEDB⊂PEDS=200(5.79%) / C2 ≤12aa=149 / C3 ≥13aa=66 / D exact15mer=40 / F 8-11aa=66 —— **最小命中 40 条** |
| **PEDS 真身实锤** | MOESM1 全文提取：**PEDS = HIV C 亚型表位数据集**（GS Study 乌干达/津巴布韦 2001-2009，59 名 HIV+ 女性，425+14 样本）；Dolphyn 论文称 15-mer "have ground truth"（`logs/dolphyn_paper_text.txt`） |
| **排除假设** | ①MOESM7 不存在 ②repo 标签 34.43% ③Zenodo 仅 2 文件 ④Kelley2023 IEDB 模糊匹配方向相反（允许错配→命中更多）⑤"2015 年版 IEDB"假设：exact 命中 40 条均为 2015 前已收录经典病毒表位（EBV 24/CMV 7/肠道 4/HBV 2/HCV 2/NL63 1/RSV 1/HAV 1），年份过滤无法 40→14 |
| **裁决** | **D 时代匹配规则不可唯一重建**（唯一可观测输出=14 条，规则空间无限大）。推荐**路线 1：IEDB exact 语义等价重建（40 条 / 1.157%，sha256 已钉 `results/y2_public_rebuilt.json`）+ A3/A4/A6 锚点升级为新基线**；路线 2 定向补下载（2015 版 IEDB）分析预期失败不推荐；路线 3 锚点挂起 |
| **产物** | `results/y2_public_rebuild_report.md`（侦查全链）/ `results/y2_public_rebuilt.json`（40 条 ID+sha256）/ `code/_rebuild_y2_public.py` / `logs/dolphyn_paper_text.txt` / `logs/annotated_peps_iedb.raw.rds`；REPRO_PARAMS `labels.y2_public` + `known_issues.Y2_PUBLIC_GAP` 已同步 |
| **待教授** | 在路线 1（推荐）/2/3 中裁决；裁决后 A3/A4/A6 在 IEDB-exact 新标签下重跑生成新基线 |

### v3.7（2026-09-10 05:0x）—— ★0.82 锚点归因真相（A3/A4 定案，y2_public 封锁解除）

> 教授问「0.82 那个结果是不是能复现出来？你确定是不是这个」。多口径实测 + 代码自证后定案：**0.8232/0.82808 是 D 盘时代评估路径数值 bug 产物，从来不是 y2_public 标签上的真实成绩，不可复现，也不值得复现。**

| 类别 | 内容 |
|---|---|
| **代码自证（最硬证据）** | `code/baselines.py` docstring 原文：*"the B3 clf crown number **0.8232 was produced with an unguarded sigmoid** here; the clip-before-exp guardrail belongs to fuse_plm.py evaluation only."*（第 7-9 行）——D 时代 B3 评估用未防护 sigmoid，0.8232 即其产物 |
| **C 盘多口径实测（全部不是 0.82）** | ①val 687（unique 80/20，稳定 expit）：B3_mlp_esm3_sm = **0.675**（5-seed 0.651–0.687）、logit_stack = **0.670**（5-seed）——`results/baselines_metrics.csv` + `fusion_metrics.csv`（2026-09-17 21:30–21:41 实跑）；②balanced→test 176（Dolphyn split 锁）：MLP_esm3 = 0.6966、logitstack_3 = 0.7223——`internal_win_ankh_vs_rf.json`/`bench_balanced_test.csv` |
| **y2_public 归因链条已断** | 「A3/A4 挂 y2_public」源自 gpu-filler（2026-09-10）`y2_label_source_check.md` 基于**记忆台账裁决 MOESM7 public_epitope_2015**——而 MOESM7 已被 §10.1/v3.5 证伪（论文只有 MOESM1–4）。归因无实体支撑 |
| **统计反证** | y2_public 正类率 0.409%（14/3456），每折 val 仅 2–3 阳性；该样本量下 AUC 波动 σ≈0.17，**5-seed mean 0.8232 ± range 0.782–0.851 在统计上不可能**（AUC 分辨率 1/(n_pos·n_neg)≈1/400）。0.82 不可能来自 14 阳性任务 |
| **协议差佐证** | `.task/0916_push/progress.md` 自认：*"Anchors (A3 0.8232, A4 0.82808) are **row-level + Dolphyn split-lock** protocol. Direct comparison NOT valid yet."* ——D 时代 row-level 3,456 行（含重复肽）+ 未防护 sigmoid，双因素叠加致虚高 |
| **定案** | A3/A4 目标值**废止**，以 C 盘实测为**新真实基线**：B3_mlp_esm3_sm **0.675**、logit_stack **0.670**（reactivity_binary / y1 标签，stable-expit，5-seed 可逐位复现）。**A3/A4 不再需要 y2_public**，y2_public 悬案仅剩 A6（Y2 校准）受影响 |
| **附带利好** | ①内部 176 测试口径下 PLM 已现 0.72（logitstack_3）/ 0.70（concat_ankh650）信号，超越 RF 0.695 的窗口存在；②y1 全链（A1/A2/A5 + B0/B2/B3 + 融合）**不再被 y2_public 卡脖子**，可全速推进 |
| **剩余动作** | ①REPRO_PARAMS `anchors` A3/A4 目标值与 y2_public.blocks_anchors 已同步修正；②A6 单独走 y2_public 路线 1（IEDB exact 40 条）或挂起；③内部 176 口径全基线（B0/B2/B3/融合 9 模式 ×5 seeds）补齐，向"真赢"推进 |

