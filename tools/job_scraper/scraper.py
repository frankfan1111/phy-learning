#!/usr/bin/env python3
"""
Boss直聘 / 猎聘 PHY 相关岗位爬虫与技能词频分析.

注意:
- 遵守 robots.txt，控制请求频率
- 部分页面需登录，本脚本使用公开搜索页 + 内置样本 JD 作为 fallback
- 仅供个人学习调研，勿用于商业爬取
"""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from dataclasses import dataclass, asdict
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

SKILL_KEYWORDS = [
    "C/C++", "C++", "Python", "MATLAB", "3GPP", "LTE", "5G", "NR", "OFDM", "MIMO",
    "LDPC", "Polar", "DSP", "FPGA", "ARM", "嵌入式", "Linux", "定点", "信道估计",
    "调制解调", "同步", "WiFi", "802.11", "NTN", "卫星", "Modem", "基带", "物理层",
    "CEVA", "NEON", "Wireshark", "Git", "深度学习", "AI", "机器学习",
]

# 内置样本 JD（来自 2025-2026 公开招聘信息摘要）
SAMPLE_JOBS = [
    {
        "source": "liepin",
        "title": "物理层软件开发工程师",
        "company": "极芯通讯",
        "city": "西安",
        "salary": "20-30k",
        "experience": "3-5年",
        "education": "硕士",
        "description": "NR/LTE/WiFi基带软件开发; C/C++/Python; 3GPP协议; CEVA DSP汇编优化; 链路验证",
    },
    {
        "source": "liepin",
        "title": "5G/NTN无线通信物理层工程师",
        "company": "京信通信",
        "city": "广州",
        "salary": "15-25k·14薪",
        "experience": "3-5年",
        "education": "硕士",
        "description": "5G NR及NTN物理层; OFDM/MIMO/波束赋形; LDPC/Polar; ARM/DSP; 3GPP R17/R18",
    },
    {
        "source": "liepin",
        "title": "终端通信协议开发工程师（物理层）",
        "company": "鼎桥",
        "city": "北京",
        "salary": "15-35k",
        "experience": "5年以上",
        "education": "本科",
        "description": "4G/5G/NTN终端PHY; 信道编解码/估计/调制解调; C/C++; 嵌入式; Modem/WiFi共存",
    },
    {
        "source": "boss",
        "title": "5G 物理层（PHY）开发工程师",
        "company": "未知",
        "city": "北京",
        "salary": "20-40k",
        "experience": "3-5年",
        "education": "本科",
        "description": "5G基站和终端PHY算法实现; 代码设计开发移植优化; 系统集成测试",
    },
    {
        "source": "boss",
        "title": "5G物理层算法工程师",
        "company": "爱瑞无线",
        "city": "成都",
        "salary": "15-30k·15薪",
        "experience": "经验不限",
        "education": "本科",
        "description": "LTE/5G算法设计; 链路仿真; 定点性能验证; 数字信号处理; DSP编程",
    },
    {
        "source": "boss",
        "title": "通信算法工程师",
        "company": "星联芯通",
        "city": "成都",
        "salary": "30-60k",
        "experience": "3-5年",
        "education": "硕士",
        "description": "低轨卫星基带芯片; 物理层算法; 浮点定点; MATLAB/C",
    },
]


@dataclass
class JobPosting:
    source: str
    title: str
    company: str
    city: str
    salary: str
    experience: str
    education: str
    description: str
    url: str = ""


def fetch_url(url: str, delay: float = 2.0) -> str | None:
    """Fetch URL with rate limiting. Returns None on failure."""
    time.sleep(delay)
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
        if resp.status_code == 200:
            return resp.text
    except requests.RequestException as exc:
        print(f"  fetch failed: {exc}")
    return None


def parse_liepin_search(html: str, keyword: str) -> list[JobPosting]:
    jobs: list[JobPosting] = []
    soup = BeautifulSoup(html, "lxml")
    for item in soup.select(".job-list-item, .jsx-xxx")[:20]:
        title_el = item.select_one("div[class*='job-title'], .job-title-box")
        if not title_el:
            continue
        title = title_el.get_text(strip=True)
        if keyword not in title and "物理" not in title and "基带" not in title:
            continue
        company_el = item.select_one(".company-name, [class*='company']")
        jobs.append(
            JobPosting(
                source="liepin",
                title=title,
                company=company_el.get_text(strip=True) if company_el else "",
                city="",
                salary="",
                experience="",
                education="",
                description=title,
            )
        )
    return jobs


def extract_skills(text: str) -> list[str]:
    found = []
    text_lower = text.lower()
    for kw in SKILL_KEYWORDS:
        if kw.lower() in text_lower or kw in text:
            found.append(kw)
    return found


def analyze_skill_frequency(jobs: list[JobPosting]) -> pd.DataFrame:
    counter: Counter = Counter()
    for job in jobs:
        text = f"{job.title} {job.description}"
        for skill in extract_skills(text):
            counter[skill] += 1
    df = pd.DataFrame(counter.most_common(), columns=["skill", "count"])
    if not df.empty:
        df["percentage"] = (df["count"] / len(jobs) * 100).round(1)
    return df


def scrape(keywords: list[str], use_live: bool = False) -> list[JobPosting]:
    jobs: list[JobPosting] = []

    if use_live:
        for kw in keywords:
            print(f"Fetching liepin: {kw}")
            url = f"https://www.liepin.com/zhaopin/?key={quote(kw)}"
            html = fetch_url(url)
            if html:
                jobs.extend(parse_liepin_search(html, kw))

    # Always include curated samples (reliable when live scrape blocked)
    for sample in SAMPLE_JOBS:
        if any(kw in sample["title"] or kw in sample["description"] for kw in keywords):
            jobs.append(JobPosting(url="", **sample))

    # Deduplicate by title+company
    seen = set()
    unique: list[JobPosting] = []
    for j in jobs:
        key = (j.title, j.company)
        if key not in seen:
            seen.add(key)
            unique.append(j)
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description="PHY job scraper and skill analyzer")
    parser.add_argument(
        "--keywords",
        type=str,
        default="物理层,基带,5G PHY,Modem",
        help="Comma-separated search keywords",
    )
    parser.add_argument("--live", action="store_true", help="Attempt live scraping (may be blocked)")
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args()

    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Keywords: {keywords}")
    jobs = scrape(keywords, use_live=args.live)
    print(f"Collected {len(jobs)} job postings")

    jobs_df = pd.DataFrame([asdict(j) for j in jobs])
    jobs_path = args.output_dir / "phy_jobs.csv"
    jobs_df.to_csv(jobs_path, index=False, encoding="utf-8-sig")
    print(f"Saved jobs to {jobs_path}")

    skills_df = analyze_skill_frequency(jobs)
    skills_path = args.output_dir / "skill_frequency.csv"
    skills_df.to_csv(skills_path, index=False, encoding="utf-8-sig")
    print(f"Saved skill frequency to {skills_path}")

    print("\nTop skills:")
    print(skills_df.head(15).to_string(index=False))

    summary = {
        "keywords": keywords,
        "job_count": len(jobs),
        "top_skills": skills_df.head(10).to_dict(orient="records"),
    }
    with open(args.output_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
