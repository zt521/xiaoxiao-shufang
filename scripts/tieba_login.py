#!/usr/bin/env python3
"""Open Tieba in system Chrome and wait for manual Baidu verification/login."""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from playwright.async_api import async_playwright


async def wait_for_login(profile: Path) -> None:
    async with async_playwright() as playwright:
        context = await playwright.chromium.launch_persistent_context(
            user_data_dir=str(profile),
            headless=False,
            channel="chrome",
            locale="zh-CN",
            viewport={"width": 1280, "height": 900},
        )
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://tieba.baidu.com/", wait_until="domcontentloaded", timeout=60000)
        print("已打开贴吧。请完成百度安全验证并登录，程序会自动检测 STOKEN/PTOKEN。", flush=True)
        for _ in range(180):
            cookies = await context.cookies("https://tieba.baidu.com")
            names = {cookie["name"] for cookie in cookies}
            if "STOKEN" in names or "PTOKEN" in names:
                print("登录成功，Cookie 已保存到 MediaCrawler 浏览器配置。", flush=True)
                await page.wait_for_timeout(3000)
                await context.close()
                return
            await page.wait_for_timeout(1000)
        print("等待登录超时。", flush=True)
        await context.close()


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--mediacrawler-root", type=Path, default=Path(r"D:\tools\MediaCrawler"))
    args = cli.parse_args()
    profile = args.mediacrawler_root / "browser_data" / "tieba_user_data_dir"
    asyncio.run(wait_for_login(profile))


if __name__ == "__main__":
    main()
