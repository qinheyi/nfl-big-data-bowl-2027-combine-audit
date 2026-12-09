#!/bin/bash
# NFL Big Data Bowl 2027 · 数据拉取脚本
# 用途：注册 Kaggle 后跑这一条，把 2.2GB 官方数据拉到本地并做完整性记录。
# 依赖：项目内 venv 已装 kaggle CLI（本机 Python 3.9 + LibreSSL，kaggle CLI 可正常运行）
# 许可提醒：数据为 CC BY-NC 4.0 → 派生表不可公开上传，只发代码 + 从原始 CSV 重建。

set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW="$HERE/data/raw"
KAGGLE="$HERE/.venv/bin/kaggle"
COMP="nfl-big-data-bowl-2027"
EXPECT_SIZE_MB=2200
MIN_FREE_MB=5000

say() { printf "\033[1;36m[fetch]\033[0m %s\n" "$*"; }
die() { printf "\033[1;31m[fetch] 失败:\033[0m %s\n" "$*" >&2; exit 1; }

say "目标目录：$RAW"
mkdir -p "$RAW" || die "无法创建 $RAW"

# 1) 凭据
CREDS=""
for c in "$HOME/.kaggle/kaggle.json" "$HERE/kaggle.json"; do
  [ -f "$c" ] && { CREDS="$c"; break; }
done
if [ -z "$CREDS" ]; then
  cat >&2 <<'EOF'

[fetch] 缺少 Kaggle 凭据，做法（两分钟）：
  1) 登录 https://www.kaggle.com → 右上角头像 → Settings → API → Create New Token
     （需要先完成邮箱验证）
  2) 下载到的 kaggle.json 放到下面任一位置：
       ~/.kaggle/kaggle.json        ← 推荐
       /Users/qhy/Desktop/ai-comp/nfl/kaggle.json
  3) 收紧权限：chmod 600 <那个文件>
  4) 回来重跑：sh /Users/qhy/Desktop/ai-comp/nfl/src/fetch_data.sh

  同时请顺手截图竞赛页的 Evaluation 与 Submission Instructions 两页
  （那两页是整篇 Writeup 的评分表）。

EOF
  exit 2
fi
say "使用凭据：$CREDS"
chmod 600 "$CREDS" 2>/dev/null || true
export KAGGLE_CONFIG_DIR="$(dirname "$CREDS")"

# 2) 磁盘
FREE_MB=$(df -m "$RAW" | awk 'NR==2{print $4}')
say "可用空间：${FREE_MB} MB（需要至少 ${MIN_FREE_MB} MB）"
[ "$FREE_MB" -lt "$MIN_FREE_MB" ] && die "磁盘空间不足，请先清理或改用外置卷"

# 3) 完整性预检：已下载过就跳过
if [ -f "$RAW/${COMP}.zip" ] && [ -d "$RAW/${COMP}" ]; then
  say "检测到已下载的数据，跳过下载步骤"
else
  say "开始下载 ${COMP}（约 ${EXPECT_SIZE_MB} MB，视网络可能较久）…"
  ( cd "$RAW" && "$KAGGLE" competitions download -c "$COMP" -p "$RAW" ) \
    || die "kaggle 下载失败；若报 401/403，多半是 API token 未生效或未接受竞赛规则"
fi

# 4) 解压
if [ -f "$RAW/${COMP}.zip" ] && [ ! -d "$RAW/${COMP}" ]; then
  say "解压中…"
  ( cd "$RAW" && unzip -q -o "${COMP}.zip" ) || die "解压失败"
fi

# 5) 清单 + 校验和
say "生成文件清单与校验和…"
( cd "$RAW" && find . -type f ! -name '*.zip' -print0 | sort -z | xargs -0 shasum -a 256 > SHA256SUMS.txt ) 2>/dev/null || true

COUNT=$(find "$RAW" -name '*.csv' | wc -l | tr -d ' ')
SIZE=$(du -sh "$RAW" | cut -f1)
say "完成：$COUNT 个 CSV，总计 $SIZE"
say "校验和已写入 $RAW/SHA256SUMS.txt"

cat <<'EOF'

[fetch] 下一步
EOF

# 只打印真实存在的脚本，避免给出跑不通的命令
step() {
  local title="$1" script="$2" note="$3"
  if [ -f "$HERE/src/$script" ]; then
    printf '  %s\n      cd /Users/qhy/Desktop/ai-comp/nfl && ./.venv/bin/python src/%s   # %s\n' \
      "$title" "$script" "$note"
  else
    printf '  %s\n      src/%s  ← 尚未就绪（造物交付中）\n' "$title" "$script"
  fi
}

step "1) 字段与覆盖度探查：" 02_profile.py "读出每个 CSV 的字段字典、缺失率、键与可连性"
step "2) 口径陷阱检查：秒表对齐" 03_check_stopwatch.py "秒表是最好一次，无法与单次 attempt 对齐"
step "3) 口径陷阱检查：跨年覆盖度" 04_check_drill_coverage.py "2024 DB drill 追踪中位仅 5.9 秒"
step "4) 实体别名与 join 稳定性" 05_check_entity_aliases.py "同名异写、跨届 id 稳定性、哪些 join 会错连"
step "5) 字段字典" 06_build_data_dictionary.py "每个文件每个字段一行，标注主键、单位、可空性与已知坑"

cat <<'EOF'
  提醒：CC BY-NC 4.0 → 派生表不要提交或上传，只发代码 + 从原始 CSV 重建。

EOF
