import requests
from requests.adapters import HTTPAdapter
from urllib3.util.ssl_ import create_urllib3_context

def download_image_direct(url, save_path="漫画图片.jpg"):
    try:
        # 1. 配置请求头（模拟浏览器，增加 Referer 更易通过反爬）
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://tu.mhttu.cc/",  # 模拟从图片所在网站跳转，降低反爬风险
            "Accept": "image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }

       

        # 3. 创建会话，禁用代理 + 挂载 SSL 适配器
        session = requests.Session()
        session.trust_env = False  # 关键：忽略系统代理配置，直接连接
        # 4. 发送请求（增加超时和重试）
        response = session.get(
            url,
            headers=headers,
            stream=True,
            timeout=15,  # 超时15秒
            allow_redirects=True  # 允许重定向（部分图片链接会跳转）
        )
        response.raise_for_status()  # 状态码非200则抛出异常

        # 5. 保存图片
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=4096):  # 增大分块，提升速度
                if chunk:
                    f.write(chunk)

        #print(f"下载成功！保存路径：{save_path}")
    except requests.exceptions.HTTPError as e:
        print(f"HTTP 错误（可能链接失效）：{e}")
        return True
    except requests.exceptions.ConnectionError as e:
        print(f"连接错误（代理/网络问题）：{e}")
        return True
    except Exception as e:
        print(f"其他错误：{e}")
        return True

if __name__=="__main__":
    url='https://tu.mhttu.cc/20255/80707/1276307/1.jpg'
    download_image_direct(url)