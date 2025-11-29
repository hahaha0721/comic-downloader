from playwright.sync_api import sync_playwright
import re
import time
from download_jpg import download_image_direct
import json
import os
from utils import *


def load_download_record(record_path="download_record.json"):
    """加载已下载记录（断点续传）"""
    if os.path.exists(record_path):
        with open(record_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}  # 空记录

def save_download_record(record, record_path="download_record.json"):
    """保存已下载记录"""
    with open(record_path, "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)

def is_image_downloaded(book_name, chapter_name, img_num, record):
    """判断图片是否已下载：返回True/False"""
    if book_name not in record:
        return False
    if chapter_name not in record[book_name]:
        return False
    return img_num in record[book_name][chapter_name]

def mark_image_downloaded(book_name, chapter_name, img_num, record):
    """标记图片为已下载"""
    if book_name not in record:
        record[book_name] = {}
    if chapter_name not in record[book_name]:
        record[book_name][chapter_name] = []
    if img_num not in record[book_name][chapter_name]:
        record[book_name][chapter_name].append(img_num)


with open("comic_links.txt", "r", encoding="utf-8") as f:
    # readlines() → 列表，每个元素是一行（含换行符\n），strip() 去除换行/空格
    link_list = [line.strip() for line in f.readlines()]
    # 过滤空行（避免无效数据）
    link_list = [link for link in link_list if link]

#调试
#print("读取后的链接列表：", link_list)
#print("数据类型：", type(link_list))  # <class 'list'>
#print("第一个链接：", link_list[0])   # 可通过索引操作


new_link=[]
for i in link_list:
    ret=re.findall("[0-9]*",i)
    new_link.append(ret)
#调试
#print(new_link)

def judge_time(month):
    if month=="04":
        return "20254"
    elif month=="05":
        return "20255"
    elif month=="06":
        return "20256"
    elif month=="07":
        return "202507"
    elif month=="08":
        return "202508"
    elif month=="09":
        return "202509"
    elif month=="10":
        return "202510"
    elif month=="11":
        return "202511"

# 加载下载记录
download_record = load_download_record()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    for i in new_link[208:300]:
        mylist=[]
        #print(i)
        name='https://www.mwai.cc/comic/'+i[0]

        page.goto(name)
        time.sleep(3)
        select_locator = page.locator(".page-select")  # 定位下拉框
        full_html = page.content()
        
        #print(full_html)
        pattern='data-id="([0-9]*?)".*?title="(.*?)"'
        describe='<p class="comic-desc">(.*?)</p>'
        book_name='<h2 class="comic-title">(.*?)</h2>'
        number='<span>(.*?)图</span>'
        time_pattern='<span>(\d{2})/\d{2}</span>'

        ret=re.findall(pattern,full_html)
        description=re.findall(describe,full_html)
        bookname=re.findall(book_name,full_html)
        num=re.findall(number,full_html)
        time_ret=re.findall(time_pattern,full_html)
        print(bookname,new_link.index(i))
        if "台版" in bookname[0] or "完整版" in bookname[0]:
            continue
        # print(description)
        # print(num)
        # print(len(ret))
        # print(len(num))
        # print(time_ret)
        # print(len(time_ret))

        for j in range(len(ret)):
            mylist.append((ret[j],num[j],time_ret[j]))
            
        time.sleep(3)
        #print(mylist)
       
    

        #print(path)
        for j in mylist:
            # 1. 清洗书目名称
            clean_book_name = clean_filename(bookname[0])
            # 2. 清洗章节名称
            clean_chapter_name = clean_filename(j[0][1])
            # 3. 拼接合法路径并创建文件夹
            path=clean_book_name
            os.makedirs(path+'/'+clean_chapter_name,exist_ok=True)
            haha=judge_time(j[2])
            for k in range(int(j[1])):
                img_url = 'https://tu.mhttu.cc/'+haha+'/'+i[0]+'/'+j[0][0]+'/'+str(k)+'.jpg'
                save_path = path+'/'+clean_chapter_name+'/'+str(k)+".jpg"
                img_num = k                      # 图片编号

                # 2. 检查是否已下载：已下载则跳过
                if is_image_downloaded(clean_book_name, clean_chapter_name, img_num, download_record):
                    print(f"✅ 跳过已下载：{save_path}")
                    continue

                # 3. 执行下载（保留原下载逻辑）
                try:
                    download_image_direct(img_url, save_path)
                    # 4. 标记为已下载并保存记录
                    mark_image_downloaded(clean_book_name, clean_chapter_name, img_num, download_record)
                    save_download_record(download_record)
                    
                except Exception as e:
                    print("下载失败")
                    continue  # 下载失败跳过，不标记
                    

browser.close()

