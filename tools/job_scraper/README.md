# PHY 岗位爬虫与技能词频分析

从 Boss 直聘 / 猎聘抓取（或内置样本）物理层相关岗位，统计技能关键词频率。

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
# 使用内置样本 JD（推荐，稳定）
python scraper.py --keywords "物理层,基带,5G PHY,Modem"

# 尝试实时爬取猎聘（可能被反爬拦截）
python scraper.py --keywords "物理层,5G" --live
```

## 输出

| 文件 | 内容 |
|------|------|
| `output/phy_jobs.csv` | 岗位列表 |
| `output/skill_frequency.csv` | 技能词频 |
| `output/summary.json` | 摘要 JSON |

## 注意事项

- 控制频率，遵守 robots.txt
- Boss/猎聘部分页面需登录 cookie，生产环境需自行配置
- 内置 `SAMPLE_JOBS` 来自 2025–2026 公开 JD 摘要，作为 fallback

## 扩展

- 添加 `--cookie` 参数支持登录态
- 定时任务：cron / Windows Task Scheduler 每周运行
- 接入钉钉/邮件新岗位提醒
