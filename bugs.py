from playwright.sync_api import sync_playwright
import re
import time

nameList=[]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://www.mwai.cc/cate/manhwa", wait_until="networkidle")

    for i in range(1,11):
        pagination_locator = page.locator(".page-select")
        
        # 方式1：按 value 属性（推荐，因为 value 是数字，不易变）
        pagination_locator.select_option(value=str(i))  # 跳转到第i页
        page.wait_for_load_state("networkidle")
        time.sleep(3)
        # 获取完整页面源代码
        full_html = page.content()
        print(full_html)
        # 若文本中是双引号 则不能用单引号来替代
        pattern='<a href="/comic/(.*?)">'
        ret=re.findall(pattern,full_html)
        for j in ret:
            nameList.append(j)

        time.sleep(5)

    nameList=list(set(nameList))
    print(nameList)
    with open("comic_links.txt", "w", encoding="utf-8") as f:
            # 方式1：每行一个链接（推荐，可读性高）
            for link in nameList:
                f.write(link + "\n")  # \n 换行
            # 方式2：所有链接用逗号分隔（一行）
            # f.write(",".join(nameList))
        
    print(f"已将 {len(nameList)} 个链接写入 comic_links.txt")
    browser.close()